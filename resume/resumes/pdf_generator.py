from io import BytesIO
from urllib.parse import urlparse
from xml.sax.saxutils import escape, quoteattr

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from .models import Resume


TEMPLATE_THEMES = {
    Resume.TEMPLATE_CLASSIC: {
        'title_font': 'Times-Bold',
        'body_font': 'Times-Roman',
        'body_bold': 'Times-Bold',
        'header_align': TA_CENTER,
        'header_style': 'rule',
        'header_rule_color': '#222222',
        'header_rule_thickness': 1.5,
        'name_color': '#222222',
        'contact_color': '#555555',
        'heading_color': '#222222',
        'heading_rule_color': '#333333',
        'heading_bg': None,
        'heading_size': 11,
        'link_color': '#2563eb',
        'body_color': '#333333',
        'muted_color': '#444444',
    },
    Resume.TEMPLATE_MODERN: {
        'title_font': 'Helvetica-Bold',
        'body_font': 'Helvetica',
        'body_bold': 'Helvetica-Bold',
        'header_align': TA_LEFT,
        'header_style': 'left_accent',
        'header_rule_color': '#2563eb',
        'header_rule_thickness': 3.5,
        'name_color': '#1e3a8a',
        'contact_color': '#4b5563',
        'heading_color': '#2563eb',
        'heading_rule_color': '#dbeafe',
        'heading_bg': None,
        'heading_size': 11,
        'link_color': '#2563eb',
        'body_color': '#374151',
        'muted_color': '#4b5563',
    },
    Resume.TEMPLATE_MINIMAL: {
        'title_font': 'Helvetica',
        'body_font': 'Helvetica',
        'body_bold': 'Helvetica-Bold',
        'header_align': TA_LEFT,
        'header_style': 'rule',
        'header_rule_color': '#e5e7eb',
        'header_rule_thickness': 0.8,
        'name_color': '#111827',
        'contact_color': '#6b7280',
        'heading_color': '#6b7280',
        'heading_rule_color': '#e5e7eb',
        'heading_bg': None,
        'heading_size': 9.5,
        'link_color': '#2563eb',
        'body_color': '#374151',
        'muted_color': '#4b5563',
    },
    Resume.TEMPLATE_PROFESSIONAL: {
        'title_font': 'Helvetica-Bold',
        'body_font': 'Helvetica',
        'body_bold': 'Helvetica-Bold',
        'header_align': TA_LEFT,
        'header_style': 'banner',
        'banner_bg': '#1e293b',
        'name_color': '#ffffff',
        'contact_color': '#cbd5e1',
        'header_link_color': '#93c5fd',
        'heading_color': '#1e293b',
        'heading_rule_color': '#1e293b',
        'heading_bg': None,
        'heading_size': 11,
        'link_color': '#2563eb',
        'body_color': '#334155',
        'muted_color': '#475569',
    },
    Resume.TEMPLATE_TECHNICAL: {
        'title_font': 'Courier-Bold',
        'body_font': 'Helvetica',
        'body_bold': 'Helvetica-Bold',
        'header_align': TA_LEFT,
        'header_style': 'rule',
        'header_rule_color': '#0f766e',
        'header_rule_thickness': 1.5,
        'name_color': '#0f172a',
        'contact_color': '#475569',
        'heading_color': '#0f766e',
        'heading_rule_color': '#0f766e',
        'heading_bg': '#f0fdfa',
        'heading_size': 10.5,
        'link_color': '#0f766e',
        'body_color': '#334155',
        'muted_color': '#475569',
    },
}


def group_skills_by_category(skills):
    """Group Skill instances by non-empty category label while preserving order."""
    grouped = {}
    for skill in skills:
        category_label = skill.category.strip() or 'Other'
        grouped.setdefault(category_label, []).append(skill)
    return list(grouped.items())


def _is_safe_http_url(url):
    if not url:
        return False
    parsed = urlparse(url.strip())
    return parsed.scheme in ('http', 'https') and bool(parsed.netloc)


def _escape_text(value):
    return escape(str(value or ''))


def _escape_multiline(value):
    return _escape_text(value).replace('\r\n', '\n').replace('\n', '<br/>')


def _format_link(url, label, color):
    safe_href = quoteattr(url.strip())
    safe_color = quoteattr(color)
    return f'<a href={safe_href} color={safe_color}><u>{escape(label)}</u></a>'


def _format_month_year(value):
    if not value:
        return ''
    return value.strftime('%b %Y')


def _format_date_range(start_date, end_date, is_current=False):
    start_str = _format_month_year(start_date)
    if is_current:
        return f'{start_str} - Present' if start_str else 'Present'
    end_str = _format_month_year(end_date)
    if start_str and end_str:
        return f'{start_str} - {end_str}'
    if start_str:
        return f'{start_str} - Present'
    return end_str


def _build_styles(theme):
    body_font = theme['body_font']
    body_bold = theme['body_bold']
    title_font = theme['title_font']

    return {
        'name': ParagraphStyle(
            'ResumeName',
            fontName=title_font,
            fontSize=20,
            leading=24,
            alignment=theme['header_align'],
            textColor=HexColor(theme['name_color']),
            spaceAfter=4,
        ),
        'contact': ParagraphStyle(
            'ResumeContact',
            fontName=body_font,
            fontSize=9.5,
            leading=13.5,
            alignment=theme['header_align'],
            textColor=HexColor(theme['contact_color']),
        ),
        'section_heading': ParagraphStyle(
            'SectionHeading',
            fontName=title_font,
            fontSize=theme['heading_size'],
            leading=theme['heading_size'] + 4,
            textColor=HexColor(theme['heading_color']),
            backColor=HexColor(theme['heading_bg']) if theme['heading_bg'] else None,
            borderPadding=(4, 6, 4, 8) if theme['heading_bg'] else (0, 0, 2, 0),
            spaceBefore=12,
            spaceAfter=4,
            keepWithNext=True,
        ),
        'item_title': ParagraphStyle(
            'ItemTitle',
            fontName=body_bold,
            fontSize=10.5,
            leading=14,
            textColor=HexColor('#111827'),
            spaceBefore=5,
            spaceAfter=1,
            keepWithNext=True,
        ),
        'item_subtitle': ParagraphStyle(
            'ItemSubtitle',
            fontName=body_font,
            fontSize=9.5,
            leading=13,
            textColor=HexColor(theme['muted_color']),
            spaceAfter=2,
            keepWithNext=True,
        ),
        'body': ParagraphStyle(
            'BodyText',
            fontName=body_font,
            fontSize=9.5,
            leading=13.5,
            textColor=HexColor(theme['body_color']),
            spaceAfter=4,
        ),
        'meta': ParagraphStyle(
            'MetaText',
            fontName=body_font,
            fontSize=9,
            leading=12.5,
            textColor=HexColor(theme['muted_color']),
            spaceAfter=2,
        ),
    }


def _build_contact_markup(resume, link_color):
    parts = []
    for text_val in (resume.email, resume.phone, resume.location):
        cleaned = (text_val or '').strip()
        if cleaned:
            parts.append(_escape_text(cleaned))

    for url, label in (
        (resume.linkedin, 'LinkedIn'),
        (resume.github, 'GitHub'),
        (resume.portfolio, 'Portfolio'),
    ):
        if _is_safe_http_url(url):
            parts.append(_format_link(url, label, link_color))

    return '  |  '.join(parts)


def _append_header(story, resume, theme, styles, doc_width):
    header_link_color = theme.get('header_link_color', theme['link_color'])
    contact_markup = _build_contact_markup(resume, header_link_color)

    header_items = [Paragraph(_escape_text(resume.full_name), styles['name'])]
    if contact_markup:
        header_items.append(Paragraph(contact_markup, styles['contact']))

    header_style = theme['header_style']
    if header_style == 'banner':
        table = Table([[header_items]], colWidths=[doc_width])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), HexColor(theme['banner_bg'])),
            ('LEFTPADDING', (0, 0), (-1, -1), 16),
            ('RIGHTPADDING', (0, 0), (-1, -1), 16),
            ('TOPPADDING', (0, 0), (-1, -1), 14),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 14),
        ]))
        story.append(table)
        story.append(Spacer(1, 8))
    elif header_style == 'left_accent':
        table = Table([[header_items]], colWidths=[doc_width])
        table.setStyle(TableStyle([
            ('LINEBEFORE', (0, 0), (0, -1), theme['header_rule_thickness'], HexColor(theme['header_rule_color'])),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('TOPPADDING', (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        story.append(table)
        story.append(Spacer(1, 8))
    else:
        story.extend(header_items)
        story.append(Spacer(1, 6))
        story.append(
            HRFlowable(
                width='100%',
                thickness=theme['header_rule_thickness'],
                color=HexColor(theme['header_rule_color']),
                spaceAfter=6,
            )
        )


def _build_section_heading_flowables(title, theme, styles):
    heading = Paragraph(_escape_text(title.upper()), styles['section_heading'])
    if not theme['heading_bg']:
        divider = HRFlowable(
            width='100%',
            thickness=0.8,
            color=HexColor(theme['heading_rule_color']),
            spaceAfter=4,
        )
    else:
        divider = Spacer(1, 3)
    return [heading, divider]


def _append_section_with_items(story, title, theme, styles, section_flowables):
    if not section_flowables:
        return
    heading_flowables = _build_section_heading_flowables(title, theme, styles)
    # Keep the section heading, underline, and first item's opening line together
    # so headings are never orphaned at the bottom of a page.
    story.append(KeepTogether(heading_flowables + [section_flowables[0]]))
    story.extend(section_flowables[1:])


def generate_resume_pdf(resume):
    """Render the given Resume and its saved sections to PDF bytes using its selected template."""
    theme = TEMPLATE_THEMES.get(resume.template, TEMPLATE_THEMES[Resume.TEMPLATE_CLASSIC])
    styles = _build_styles(theme)

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=42,
        rightMargin=42,
        topMargin=38,
        bottomMargin=38,
        title=resume.title or resume.full_name,
        author=resume.full_name,
    )

    story = []
    _append_header(story, resume, theme, styles, doc.width)

    summary = (resume.summary or '').strip()
    if summary:
        _append_section_with_items(
            story,
            'Professional Summary',
            theme,
            styles,
            [Paragraph(_escape_multiline(summary), styles['body'])],
        )

    educations = list(resume.educations.all())
    if educations:
        edu_flowables = []
        for edu in educations:
            meta_parts = [_escape_text(edu.institution)]
            if edu.field_of_study:
                meta_parts.append(_escape_text(edu.field_of_study))
            date_text = _format_date_range(edu.start_date, edu.end_date, False)
            if date_text:
                meta_parts.append(_escape_text(date_text))
            edu_flowables.append(
                KeepTogether([
                    Paragraph(_escape_text(edu.degree), styles['item_title']),
                    Paragraph(' — '.join(meta_parts), styles['item_subtitle']),
                ])
            )
            if edu.description:
                edu_flowables.append(Paragraph(_escape_multiline(edu.description), styles['body']))
        _append_section_with_items(story, 'Education', theme, styles, edu_flowables)

    experiences = list(resume.experiences.all())
    if experiences:
        exp_flowables = []
        for exp in experiences:
            date_text = _format_date_range(exp.start_date, exp.end_date, exp.currently_working)
            subtitle = _escape_text(exp.company)
            if date_text:
                subtitle = f'{subtitle} — {_escape_text(date_text)}'
            exp_flowables.append(
                KeepTogether([
                    Paragraph(_escape_text(exp.position), styles['item_title']),
                    Paragraph(subtitle, styles['item_subtitle']),
                ])
            )
            if exp.description:
                exp_flowables.append(Paragraph(_escape_multiline(exp.description), styles['body']))
        _append_section_with_items(story, 'Experience', theme, styles, exp_flowables)

    projects = list(resume.projects.all())
    if projects:
        proj_flowables = []
        for project in projects:
            proj_flowables.append(Paragraph(_escape_text(project.title), styles['item_title']))
            if project.description:
                proj_flowables.append(Paragraph(_escape_multiline(project.description), styles['body']))
            if project.technologies:
                proj_flowables.append(
                    Paragraph(
                        f'<b>Technologies:</b> {_escape_text(project.technologies)}',
                        styles['meta'],
                    )
                )
            link_parts = []
            if _is_safe_http_url(project.github_url):
                link_parts.append(
                    f'<b>GitHub:</b> {_format_link(project.github_url, "View Code", theme["link_color"])}'
                )
            if _is_safe_http_url(project.live_url):
                link_parts.append(
                    f'<b>Live Demo:</b> {_format_link(project.live_url, "View Project", theme["link_color"])}'
                )
            if link_parts:
                proj_flowables.append(Paragraph('  |  '.join(link_parts), styles['meta']))
        _append_section_with_items(story, 'Projects', theme, styles, proj_flowables)

    grouped_skills = group_skills_by_category(resume.skills.all())
    if grouped_skills:
        skill_flowables = [
            Paragraph(
                f'<b>{_escape_text(category)}:</b> ' + ', '.join(_escape_text(s.name) for s in category_skills),
                styles['body'],
            )
            for category, category_skills in grouped_skills
        ]
        _append_section_with_items(story, 'Technical Skills', theme, styles, skill_flowables)

    certifications = list(resume.certifications.all())
    if certifications:
        cert_flowables = []
        for cert in certifications:
            cert_block = [Paragraph(_escape_text(cert.name), styles['item_title'])]
            cert_meta = [f'<b>Issued by:</b> {_escape_text(cert.organization)}']
            if cert.issue_date:
                cert_meta.append(
                    f'<b>Issue Date:</b> {_escape_text(_format_month_year(cert.issue_date))}'
                )
            cert_block.append(Paragraph('  |  '.join(cert_meta), styles['meta']))
            if _is_safe_http_url(cert.credential_url):
                cert_block.append(
                    Paragraph(
                        f'<b>Credential:</b> {_format_link(cert.credential_url, "View Certificate", theme["link_color"])}',
                        styles['meta'],
                    )
                )
            cert_flowables.append(KeepTogether(cert_block))
        _append_section_with_items(story, 'Certifications', theme, styles, cert_flowables)

    doc.build(story)
    return buffer.getvalue()
