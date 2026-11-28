import hashlib
import json
import os
import re
from urllib import error as urllib_error
from urllib import request as urllib_request

from django.core.cache import cache


ATS_DISCLAIMER = (
    'This estimated score is based on resume completeness, keyword alignment, '
    'and clarity heuristics. It is informational only and does not guarantee '
    'ATS compatibility or interview selection.'
)

WEAK_ACTION_VERBS = {
    'worked on': 'Built / Engineered',
    'helped with': 'Collaborated on / Delivered',
    'responsible for': 'Led / Owned',
    'assisted in': 'Contributed to / Supported',
    'assisted with': 'Contributed to / Supported',
    'handled': 'Managed / Executed',
    'did': 'Executed / Implemented',
    'made': 'Created / Developed',
    'tried to': 'Initiated / Drove',
    'participated in': 'Contributed to',
}

KNOWN_TECH_KEYWORDS = [
    'python', 'django', 'flask', 'fastapi', 'javascript', 'typescript', 'react',
    'angular', 'vue', 'node.js', 'nodejs', 'html', 'css', 'sql', 'postgresql',
    'mysql', 'sqlite', 'mongodb', 'redis', 'docker', 'kubernetes', 'aws',
    'azure', 'gcp', 'git', 'github', 'ci/cd', 'rest api', 'restful', 'graphql',
    'linux', 'java', 'c++', 'c#', 'go', 'rust', 'pandas', 'numpy',
    'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'scikit-learn',
    'microservices', 'agile', 'scrum', 'unit testing', 'pytest', 'tdd',
    'system design', 'data structures', 'algorithms', 'oop', 'celery', 'nginx',
]

STOPWORDS = {
    'about', 'above', 'after', 'again', 'against', 'all', 'also', 'among', 'and',
    'any', 'are', 'around', 'because', 'been', 'before', 'being', 'below',
    'between', 'both', 'build', 'building', 'but', 'can', 'candidate', 'company',
    'could', 'create', 'creating', 'data', 'days', 'demonstrated', 'design',
    'develop', 'developer', 'developing', 'development', 'does', 'doing', 'done',
    'each', 'either', 'engineer', 'engineering', 'ensure', 'environment', 'every',
    'experience', 'experienced', 'familiar', 'for', 'from', 'good', 'great',
    'have', 'having', 'help', 'here', 'high', 'highly', 'ideal', 'include',
    'including', 'into', 'job', 'knowledge', 'large', 'like', 'looking', 'make',
    'manage', 'may', 'more', 'most', 'must', 'need', 'new', 'not', 'only',
    'other', 'our', 'out', 'over', 'part', 'people', 'plus', 'position',
    'preferred', 'problem', 'problems', 'product', 'products', 'project',
    'projects', 'provide', 'qualifications', 'related', 'required',
    'requirements', 'responsibilities', 'role', 'same', 'scale', 'seeking',
    'should', 'similar', 'skills', 'software', 'solutions', 'some', 'strong',
    'such', 'support', 'system', 'systems', 'team', 'teams', 'technical',
    'technologies', 'technology', 'than', 'that', 'the', 'their', 'them', 'then',
    'there', 'these', 'they', 'this', 'those', 'through', 'time', 'tools',
    'understand', 'understanding', 'use', 'used', 'using', 'very', 'want',
    'well', 'what', 'when', 'where', 'which', 'while', 'who', 'will', 'with',
    'within', 'work', 'working', 'works', 'would', 'year', 'years', 'you', 'your',
}


def build_resume_snapshot(resume):
    """Collect saved resume sections into a structured dictionary for analysis."""
    educations = list(resume.educations.all())
    experiences = list(resume.experiences.all())
    projects = list(resume.projects.all())
    skills = list(resume.skills.all())
    certifications = list(resume.certifications.all())

    text_chunks = [
        resume.title or '',
        resume.summary or '',
    ]
    for edu in educations:
        text_chunks.extend([edu.degree, edu.institution, edu.field_of_study, edu.description])
    for exp in experiences:
        text_chunks.extend([exp.position, exp.company, exp.description])
    for proj in projects:
        text_chunks.extend([proj.title, proj.description, proj.technologies])
    for skill in skills:
        text_chunks.extend([skill.name, skill.category])
    for cert in certifications:
        text_chunks.extend([cert.name, cert.organization])

    combined_text = '\n'.join(chunk for chunk in text_chunks if chunk)

    return {
        'title': resume.title or '',
        'full_name': resume.full_name or '',
        'email': resume.email or '',
        'phone': resume.phone or '',
        'location': resume.location or '',
        'linkedin': resume.linkedin or '',
        'github': resume.github or '',
        'portfolio': resume.portfolio or '',
        'summary': (resume.summary or '').strip(),
        'educations': educations,
        'experiences': experiences,
        'projects': projects,
        'skills': skills,
        'certifications': certifications,
        'combined_text': combined_text,
    }


def _snapshot_cache_key(prefix, resume, extra=''):
    snapshot = build_resume_snapshot(resume)
    raw = '|'.join([
        str(resume.id),
        str(resume.updated_at),
        snapshot['combined_text'],
        str(len(snapshot['educations'])),
        str(len(snapshot['experiences'])),
        str(len(snapshot['projects'])),
        str(len(snapshot['skills'])),
        str(len(snapshot['certifications'])),
        extra,
    ])
    digest = hashlib.sha256(raw.encode('utf-8')).hexdigest()[:24]
    return f'resumes_ai_{prefix}_{digest}'


def _get_api_provider_config():
    gemini_key = (
        os.environ.get('GEMINI_API_KEY')
        or os.environ.get('GOOGLE_API_KEY')
        or ''
    ).strip()
    if gemini_key:
        return {
            'provider': 'gemini',
            'api_key': gemini_key,
            'model': os.environ.get('GEMINI_MODEL', 'gemini-3.8-flash').strip(),
        }

    openai_key = os.environ.get('OPENAI_API_KEY', '').strip()
    if openai_key:
        return {
            'provider': 'openai',
            'api_key': openai_key,
            'model': os.environ.get('OPENAI_MODEL', 'gpt-4o-mini').strip(),
        }

    return None


def _extract_json_object(raw_text):
    cleaned = (raw_text or '').strip()
    if cleaned.startswith('```'):
        cleaned = re.sub(r'^```(?:json)?\s*', '', cleaned)
        cleaned = re.sub(r'\s*```$', '', cleaned)
    return json.loads(cleaned)


def _call_llm_json(prompt, timeout=15):
    """Call configured backend AI provider and return parsed JSON, or None if unavailable."""
    config = _get_api_provider_config()
    if not config:
        return None, None

    try:
        if config['provider'] == 'gemini':
            url = (
                f'https://generativelanguage.googleapis.com/v1beta/models/'
                f'{config["model"]}:generateContent'
            )
            payload = {
                'contents': [{'parts': [{'text': prompt}]}],
                'generationConfig': {
                    'responseMimeType': 'application/json',
                    'temperature': 0.4,
                },
            }
            headers = {
                'Content-Type': 'application/json',
                'x-goog-api-key': config['api_key'],
            }
            req = urllib_request.Request(
                url,
                data=json.dumps(payload).encode('utf-8'),
                headers=headers,
                method='POST',
            )
            with urllib_request.urlopen(req, timeout=timeout) as resp:
                body = json.loads(resp.read().decode('utf-8'))
            text = body['candidates'][0]['content']['parts'][0]['text']
            return _extract_json_object(text), None

        if config['provider'] == 'openai':
            url = 'https://api.openai.com/v1/chat/completions'
            payload = {
                'model': config['model'],
                'messages': [
                    {
                        'role': 'system',
                        'content': 'You are a helpful career and ATS resume assistant. Return valid JSON only.',
                    },
                    {'role': 'user', 'content': prompt},
                ],
                'response_format': {'type': 'json_object'},
                'temperature': 0.4,
            }
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {config["api_key"]}',
            }
            req = urllib_request.Request(
                url,
                data=json.dumps(payload).encode('utf-8'),
                headers=headers,
                method='POST',
            )
            with urllib_request.urlopen(req, timeout=timeout) as resp:
                body = json.loads(resp.read().decode('utf-8'))
            text = body['choices'][0]['message']['content']
            return _extract_json_object(text), None

    except (urllib_error.URLError, urllib_error.HTTPError, TimeoutError, KeyError, IndexError, ValueError, TypeError) as exc:
        return None, f'AI service unavailable ({exc.__class__.__name__}); using local analysis instead.'

    return None, None


def _format_snapshot_for_prompt(snapshot):
    lines = [
        f"Title: {snapshot['title']}",
        f"Target/Current Name: {snapshot['full_name']}",
        f"Summary: {snapshot['summary'] or 'None'}",
        'Skills: ' + (', '.join(s.name for s in snapshot['skills']) or 'None'),
        'Education:',
    ]
    for edu in snapshot['educations']:
        lines.append(f"- {edu.degree} in {edu.field_of_study or 'General'} at {edu.institution}")
    lines.append('Experience:')
    for exp in snapshot['experiences']:
        lines.append(f"- {exp.position} at {exp.company}: {exp.description}")
    lines.append('Projects:')
    for proj in snapshot['projects']:
        lines.append(f"- {proj.title} ({proj.technologies}): {proj.description}")
    lines.append('Certifications:')
    for cert in snapshot['certifications']:
        lines.append(f"- {cert.name} by {cert.organization}")
    return '\n'.join(lines)


def _compose_fallback_summary(snapshot, target_role):
    role_label = (target_role or snapshot['title'] or 'Software Professional').strip()
    skills_list = [s.name.strip() for s in snapshot['skills'] if s.name.strip()]
    top_skills = ', '.join(skills_list[:6])

    sentences = []
    if snapshot['experiences']:
        latest_exp = snapshot['experiences'][0]
        sentence = f'Results-driven {role_label} with hands-on experience as {latest_exp.position} at {latest_exp.company}'
        if top_skills:
            sentence += f', specializing in {top_skills}'
        sentences.append(sentence + '.')
    elif top_skills:
        sentences.append(f'Motivated {role_label} skilled in {top_skills}.')
    else:
        sentences.append(f'Motivated {role_label} focused on delivering reliable, high-quality work.')

    if snapshot['projects']:
        project_titles = ', '.join(p.title for p in snapshot['projects'][:2])
        sentences.append(
            f'Demonstrated practical problem-solving by building projects including {project_titles}.'
        )

    if snapshot['educations']:
        latest_edu = snapshot['educations'][0]
        edu_text = latest_edu.degree
        if latest_edu.field_of_study:
            edu_text += f' in {latest_edu.field_of_study}'
        sentences.append(f'Academic background in {edu_text} from {latest_edu.institution}.')

    if snapshot['certifications']:
        cert = snapshot['certifications'][0]
        sentences.append(f'Certified in {cert.name} ({cert.organization}).')

    return ' '.join(sentences)


def generate_professional_summary(resume, target_role=''):
    """Generate a tailored professional summary from saved resume sections and target role."""
    cleaned_role = (target_role or '').strip()
    cache_key = _snapshot_cache_key('summary', resume, cleaned_role.lower())
    cached = cache.get(cache_key)
    if cached:
        return {**cached, 'cached': True}

    snapshot = build_resume_snapshot(resume)
    role_for_prompt = cleaned_role or snapshot['title'] or 'Target Professional Role'

    prompt = (
        'Write a concise, ATS-friendly 3-to-4 sentence professional resume summary '
        'strictly grounded in the candidate data below. Do not invent employers, degrees, '
        'or skills that are not present.\n'
        f'Target Job Role: {role_for_prompt}\n\n'
        f'{_format_snapshot_for_prompt(snapshot)}\n\n'
        'Return JSON: {"summary": "..."}'
    )

    ai_data, api_warning = _call_llm_json(prompt)
    if ai_data and isinstance(ai_data.get('summary'), str) and ai_data['summary'].strip():
        result = {
            'summary': ai_data['summary'].strip(),
            'source': 'ai',
            'notice': '',
            'cached': False,
        }
    else:
        result = {
            'summary': _compose_fallback_summary(snapshot, cleaned_role),
            'source': 'local_fallback',
            'notice': api_warning or (
                'Generated using local resume synthesis. Set GEMINI_API_KEY or OPENAI_API_KEY '
                'in environment variables for LLM-powered generation.'
            ),
            'cached': False,
        }

    cache.set(cache_key, result, timeout=300)
    return result


def extract_keywords_from_text(text):
    """Extract normalized technical terms and significant domain keywords from text."""
    lowered = (text or '').lower()
    found = []
    seen = set()

    for tech in KNOWN_TECH_KEYWORDS:
        pattern = r'(?<![a-z0-9])' + re.escape(tech) + r'(?![a-z0-9])'
        if re.search(pattern, lowered) and tech not in seen:
            seen.add(tech)
            found.append(tech)

    tokens = re.findall(r'[a-z][a-z0-9+#./-]{2,}', lowered)
    freq = {}
    for token in tokens:
        token = token.strip('.-/')
        if len(token) < 3 or token in STOPWORDS or token in seen:
            continue
        freq[token] = freq.get(token, 0) + 1

    ranked_tokens = sorted(freq.items(), key=lambda item: (-item[1], item[0]))
    for token, _ in ranked_tokens[:15]:
        if token not in seen:
            seen.add(token)
            found.append(token)

    return found


def match_job_description(resume, job_description):
    """Compare a job description against saved resume skills and content."""
    cleaned_jd = (job_description or '').strip()
    cache_key = _snapshot_cache_key('job_match', resume, cleaned_jd)
    cached = cache.get(cache_key)
    if cached:
        return {**cached, 'cached': True}

    snapshot = build_resume_snapshot(resume)
    resume_lower = snapshot['combined_text'].lower()
    saved_skill_names = {s.name.strip().lower(): s.name.strip() for s in snapshot['skills'] if s.name.strip()}

    jd_keywords = extract_keywords_from_text(cleaned_jd)
    matching_skills = []
    missing_skills = []

    for kw in jd_keywords:
        pattern = r'(?<![a-z0-9])' + re.escape(kw) + r'(?![a-z0-9])'
        display_label = saved_skill_names.get(kw, kw.title() if len(kw) > 3 else kw.upper())
        if kw in saved_skill_names or re.search(pattern, resume_lower):
            matching_skills.append(display_label)
        else:
            missing_skills.append(display_label)

    # Also surface saved resume skills explicitly mentioned in the JD
    for lower_name, original_name in saved_skill_names.items():
        pattern = r'(?<![a-z0-9])' + re.escape(lower_name) + r'(?![a-z0-9])'
        if re.search(pattern, cleaned_jd.lower()) and original_name not in matching_skills:
            matching_skills.append(original_name)

    total_checked = len(matching_skills) + len(missing_skills)
    match_percentage = round((len(matching_skills) / total_checked) * 100) if total_checked else 0

    suggestions = []
    if missing_skills:
        suggestions.append(
            'If you have experience with them, add relevant skills/keywords such as: '
            + ', '.join(missing_skills[:6]) + '.'
        )
    if not snapshot['summary']:
        suggestions.append('Add a tailored Professional Summary highlighting alignment with this role.')
    if not snapshot['experiences'] and not snapshot['projects']:
        suggestions.append('Add detailed Experience or Project entries demonstrating hands-on impact.')
    elif not re.search(r'\d', snapshot['combined_text']):
        suggestions.append('Quantify achievements in your experience or projects with measurable metrics.')
    if not suggestions:
        suggestions.append('Strong keyword alignment detected. Tailor your summary and top bullets to mirror the role priorities.')

    prompt = (
        'Compare the candidate resume with the job description below. '
        'Return JSON with keys: "matching_skills" (list of strings), '
        '"missing_skills" (list of strings), "relevant_keywords" (list of strings), '
        '"suggested_improvements" (list of concise strings). Only cite facts from the resume.\n\n'
        f'Job Description:\n{cleaned_jd[:4000]}\n\n'
        f'Resume:\n{_format_snapshot_for_prompt(snapshot)}'
    )
    ai_data, api_warning = _call_llm_json(prompt)

    if ai_data and isinstance(ai_data.get('suggested_improvements'), list):
        result = {
            'matching_skills': ai_data.get('matching_skills') or matching_skills,
            'missing_skills': ai_data.get('missing_skills') or missing_skills,
            'relevant_keywords': ai_data.get('relevant_keywords') or jd_keywords[:12],
            'suggested_improvements': [str(item) for item in ai_data['suggested_improvements'][:6]] or suggestions,
            'match_percentage': match_percentage,
            'source': 'ai',
            'notice': '',
            'disclaimer': ATS_DISCLAIMER,
            'cached': False,
        }
    else:
        result = {
            'matching_skills': matching_skills,
            'missing_skills': missing_skills,
            'relevant_keywords': jd_keywords[:12],
            'suggested_improvements': suggestions,
            'match_percentage': match_percentage,
            'source': 'local_fallback',
            'notice': api_warning or (
                'Analyzed using local keyword extraction. Set GEMINI_API_KEY or OPENAI_API_KEY '
                'for AI-assisted semantic matching.'
            ),
            'disclaimer': ATS_DISCLAIMER,
            'cached': False,
        }

    cache.set(cache_key, result, timeout=300)
    return result


def analyze_resume_ats(resume, job_description=''):
    """Analyze resume completeness, action verbs, formatting, clarity, and JD alignment."""
    cleaned_jd = (job_description or '').strip()
    cache_key = _snapshot_cache_key('ats', resume, cleaned_jd)
    cached = cache.get(cache_key)
    if cached:
        return {**cached, 'cached': True}

    snapshot = build_resume_snapshot(resume)
    score = 0
    missing_sections = []
    formatting_issues = []
    weak_verbs_found = []
    grammar_clarity_notes = []
    missing_keywords = []
    jd_alignment_summary = ''

    # 1. Section completeness (up to 45 pts)
    if snapshot['summary']:
        score += 10
        if len(snapshot['summary']) < 50:
            grammar_clarity_notes.append('Professional summary is very brief; aim for 2–4 impactful sentences.')
    else:
        missing_sections.append('Professional Summary')

    if snapshot['educations']:
        score += 10
    else:
        missing_sections.append('Education')

    if snapshot['experiences']:
        score += 12
    else:
        missing_sections.append('Experience (add work history or internships if available)')

    if snapshot['projects']:
        score += 8
    else:
        missing_sections.append('Projects')

    if snapshot['skills']:
        score += 5
    else:
        missing_sections.append('Technical Skills')

    # 2. Contact & formatting checks (up to 15 pts)
    if snapshot['email'] and snapshot['phone']:
        score += 8
    else:
        formatting_issues.append('Ensure both email address and phone number are provided.')

    if snapshot['location']:
        score += 3
    else:
        formatting_issues.append('Consider adding your city/location.')

    if snapshot['linkedin'] or snapshot['github'] or snapshot['portfolio']:
        score += 4
    else:
        formatting_issues.append('Add at least one professional link (LinkedIn, GitHub, or Portfolio).')

    if snapshot['skills'] and any(not s.category.strip() for s in snapshot['skills']):
        formatting_issues.append('Assign categories to uncategorized skills for clearer ATS grouping.')

    if snapshot['projects'] and any(not p.technologies.strip() for p in snapshot['projects']):
        formatting_issues.append('List technologies used on all projects to improve technical keyword coverage.')

    # 3. Action verbs & clarity (up to 25 pts)
    detail_texts = [
        ('Experience: ' + e.position, e.description) for e in snapshot['experiences'] if e.description
    ] + [
        ('Project: ' + p.title, p.description) for p in snapshot['projects'] if p.description
    ]

    if detail_texts:
        score += 10
        for label, text in detail_texts:
            lowered = text.lower()
            for weak, replacement in WEAK_ACTION_VERBS.items():
                if re.search(r'\b' + re.escape(weak) + r'\b', lowered):
                    weak_verbs_found.append(f'{label} uses "{weak}" — consider "{replacement}".')
            if len(text.strip()) < 35:
                grammar_clarity_notes.append(f'{label} description is very short; expand on actions and outcomes.')
            if re.search(r'\b(\w+)\s+\1\b', lowered):
                grammar_clarity_notes.append(f'{label} may contain a repeated consecutive word.')

        if not weak_verbs_found:
            score += 8
        else:
            score += max(2, 8 - len(weak_verbs_found) * 2)

        if any(re.search(r'\d', text) for _, text in detail_texts):
            score += 7
        else:
            grammar_clarity_notes.append('Add measurable metrics (e.g., latency reduced by 30%, 5k+ users) to strengthen impact.')
            score += 2
    else:
        grammar_clarity_notes.append('Add detailed descriptions to your experience and projects using strong action verbs.')

    # 4. Job description alignment (up to 15 pts, or general depth bonus)
    if cleaned_jd:
        jd_match = match_job_description(resume, cleaned_jd)
        missing_keywords = jd_match['missing_skills']
        match_pct = jd_match['match_percentage']
        score += round((match_pct / 100) * 15)
        jd_alignment_summary = (
            f'Estimated {match_pct}% keyword overlap with the provided job description '
            f'({len(jd_match["matching_skills"])} matched, {len(missing_keywords)} missing).'
        )
    else:
        if len(snapshot['skills']) >= 5:
            score += 8
        elif snapshot['skills']:
            score += 4
        if snapshot['certifications']:
            score += 4
        if len(snapshot['projects']) >= 2 or len(snapshot['experiences']) >= 2:
            score += 3
        jd_alignment_summary = 'Provide a job description to check role-specific keyword alignment.'

    score = max(0, min(100, score))

    prompt = (
        'Review this resume for ATS readiness, grammar/clarity, weak action verbs, and '
        'job alignment. Return JSON with keys: "grammar_clarity_notes" (list of strings), '
        '"missing_keywords" (list of strings), "formatting_issues" (list of strings).\n\n'
        f'Job Description: {cleaned_jd[:3000] or "None provided"}\n\n'
        f'Resume:\n{_format_snapshot_for_prompt(snapshot)}'
    )
    ai_data, api_warning = _call_llm_json(prompt)

    source = 'local_fallback'
    notice = api_warning or (
        'Analyzed using local ATS heuristics. Set GEMINI_API_KEY or OPENAI_API_KEY '
        'for LLM-powered writing feedback.'
    )

    if ai_data:
        source = 'ai'
        notice = ''
        for note in ai_data.get('grammar_clarity_notes') or []:
            if isinstance(note, str) and note.strip() and note not in grammar_clarity_notes:
                grammar_clarity_notes.append(note.strip())
        if not missing_keywords and isinstance(ai_data.get('missing_keywords'), list):
            missing_keywords = [str(k).strip() for k in ai_data['missing_keywords'] if str(k).strip()][:10]

    result = {
        'score': score,
        'missing_sections': missing_sections,
        'formatting_issues': formatting_issues,
        'weak_verbs': weak_verbs_found,
        'grammar_clarity_notes': grammar_clarity_notes,
        'missing_keywords': missing_keywords,
        'jd_alignment_summary': jd_alignment_summary,
        'disclaimer': ATS_DISCLAIMER,
        'source': source,
        'notice': notice,
        'cached': False,
    }

    cache.set(cache_key, result, timeout=300)
    return result
