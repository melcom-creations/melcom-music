"""Render the original bilingual fiction as illustrated reading pages."""

from html import escape
import math
import re


STORY_FOLDER = 'stuff/quantum_deception'
START_IMAGE = STORY_FOLDER + '/Quantum_Deception_16x9_Noir_2560-START.jpg'
END_IMAGE = STORY_FOLDER + '/Quantum_Deception_16x9_Noir_2560-ENDE.jpg'
ROUTES = {'en': 'stories/quantum-deception.html', 'de': 'stories/quantum-deception-de.html'}
COPY = {
    'en': {
        'source': 'Quantum_Deception_The_Final_Case_EN_US.md', 'lang': 'en-US',
        'description': 'The Final Case: the illustrated noir short story behind Quantum Deception. Chicago, Christmas Eve, 2099. A story by melcom.',
        'eyebrow': 'THE STORY BEHIND THE MUSIC',
        'introduction': 'Chicago. Christmas Eve, 2099. A missing wife. One final case.',
        'byline': 'A short story by melcom', 'reading': 'About {minutes} minutes',
        'structure': '11 chapters and an epilogue', 'start': 'Start reading',
        'back': 'Back to the track', 'print': 'Print / save PDF',
        'contents': 'Chapters', 'progress': 'Reading progress',
        'snow_on': 'Snowfall on', 'snow_off': 'Snowfall off',
        'opening_alt': 'A lone detective on a snow-covered riverside in Chicago, beneath the title Quantum Deception - The Final Case.',
        'ending_alt': 'The snow-covered Chicago riverside at the end of the story.',
        'opening_expand': 'Enlarge the opening illustration', 'ending_expand': 'Enlarge the epilogue illustration',
        'ending_title': 'The Final Case - Epilogue',
        'ending_caption': 'Chicago. New Year\'s Eve, 2099.',
        'end_heading': 'The music behind the story.',
        'end_copy': 'Return to Quantum Deception for the track, downloads, and production notes.',
    },
    'de': {
        'source': 'Quantum_Deception_The_Final_Case_DE_DE.md', 'lang': 'de-DE',
        'description': 'The Final Case: die illustrierte Noir-Kurzgeschichte hinter Quantum Deception. Chicago, Heiligabend 2099. Eine Geschichte von melcom.',
        'eyebrow': 'DIE GESCHICHTE HINTER DER MUSIK',
        'introduction': 'Chicago. Heiligabend, 2099. Eine verschwundene Ehefrau. Ein letzter Fall.',
        'byline': 'Eine Kurzgeschichte von melcom', 'reading': 'Etwa {minutes} Minuten',
        'structure': '11 Kapitel und ein Epilog', 'start': 'Geschichte lesen',
        'back': 'Zurück zum Track', 'print': 'Drucken / PDF',
        'contents': 'Kapitel', 'progress': 'Lesefortschritt',
        'snow_on': 'Schneefall an', 'snow_off': 'Schneefall aus',
        'opening_alt': 'Ein einsamer Detektiv am verschneiten Flussufer in Chicago unter dem Titel Quantum Deception - The Final Case.',
        'ending_alt': 'Das verschneite Flussufer von Chicago am Ende der Geschichte.',
        'opening_expand': 'Anfangsbild vergrößern', 'ending_expand': 'Epilogbild vergrößern',
        'ending_title': 'The Final Case - Epilog',
        'ending_caption': 'Chicago. Silvesterabend, 2099.',
        'end_heading': 'Die Musik zur Geschichte.',
        'end_copy': 'Zurück zu Quantum Deception: Track, Downloads und Hintergrund zur Produktion.',
    },
}


def inline_markdown(text):
    """Keep the author's emphasis without accepting HTML from the source."""
    text = escape(text, quote=False)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    return re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<em>\1</em>', text)


def parse_story(markdown):
    """Retain every paragraph, chapter heading, and the original ending."""
    title = ''
    chapters = []
    paragraph = []

    def flush():
        if paragraph:
            if not chapters:
                raise ValueError('Story paragraph precedes the first chapter')
            chapters[-1]['paragraphs'].append(('p', '\n'.join(paragraph)))
            paragraph.clear()

    for line in markdown.splitlines():
        if line.startswith('# '):
            flush()
            if not title:
                title = line[2:].strip()
            else:
                chapters.append({'id': 'epilogue', 'title': line[2:].strip(), 'paragraphs': []})
        elif line.startswith('## '):
            flush()
            chapters.append({'id': f'chapter-{len(chapters) + 1}', 'title': line[3:].strip(), 'paragraphs': []})
        elif not line.strip():
            flush()
        elif line.strip() == '---':
            flush()
            chapters[-1]['paragraphs'].append(('hr', ''))
        else:
            paragraph.append(line)
    flush()
    if len(chapters) != 12 or chapters[-1]['id'] != 'epilogue':
        raise ValueError('Expected eleven chapters and an epilogue')
    return title, chapters


def reading_page(root, language):
    copy = COPY[language]
    route = ROUTES[language]
    markdown = (root / STORY_FOLDER / copy['source']).read_text(encoding='utf-8-sig')
    title, chapters = parse_story(markdown)
    minutes = max(1, math.ceil(len(re.findall(r'\b\w+\b', markdown)) / 200))
    e = lambda text: escape(str(text), quote=True)
    language_links = ''.join(
        f'<a href="{ROUTES[key]}" hreflang="{COPY[key]["lang"]}" lang="{COPY[key]["lang"]}"'
        + (' aria-current="page"' if key == language else '')
        + f'>{label}</a>'
        for key, label in [('en', 'English'), ('de', 'Deutsch')]
    )
    toc = ''.join(f'<a href="{route}#{chapter["id"]}" data-story-chapter-link="{chapter["id"]}">{e(chapter["title"])}</a>' for chapter in chapters)
    sections = []
    for chapter in chapters:
        paragraphs = []
        for kind, raw in chapter['paragraphs']:
            if kind == 'hr':
                paragraphs.append('<hr class="story-scene-break">')
                continue
            if raw.strip() == '**FIN!**':
                paragraphs.append(
                    f'<figure class="story-ending" data-gallery-scope><a class="track-image-link story-art-link" href="{END_IMAGE}" aria-label="{e(copy["ending_expand"])}">'
                    f'<img src="{END_IMAGE}" alt="{e(copy["ending_alt"])}" title="{e(copy["ending_title"])}"'
                    f' width="2560" height="1440" loading="lazy" decoding="async"></a>'
                    f'<figcaption>{e(copy["ending_caption"])}</figcaption></figure>'
                )
                cls = 'story-fin'
            elif raw.startswith('©'):
                cls = 'story-copyright'
            else:
                cls = 'story-paragraph'
            paragraphs.append(f'<p class="{cls}">{inline_markdown(raw)}</p>')
        sections.append(
            f'<section class="story-chapter" id="{chapter["id"]}" aria-labelledby="{chapter["id"]}-title">'
            f'<h2 id="{chapter["id"]}-title">{e(chapter["title"])}</h2>' + ''.join(paragraphs) + '</section>'
        )
    snow = ''.join(
        f'<i style="--x:{(index * 37 + 11) % 100}%;--delay:-{index * .83:.2f}s;--duration:{12 + index % 8}s;--size:{2 + index % 3}px"></i>'
        for index in range(28)
    )
    body = f'''<main id="main-content" class="wrap story-reader" data-story-reader data-story-language="{language}">
<header class="story-heading"><p class="story-eyebrow">{e(copy['eyebrow'])}</p>
<h1>Quantum Deception<span>The Final Case</span></h1>
<p class="story-introduction">{e(copy['introduction'])}</p>
<div class="story-byline"><span>{e(copy['byline'])}</span><span>{e(copy['reading'].format(minutes=minutes))}</span><span>{e(copy['structure'])}</span></div></header>
<figure class="story-opening" data-gallery-scope><a class="track-image-link story-art-link" href="{START_IMAGE}" aria-label="{e(copy['opening_expand'])}"><img src="{START_IMAGE}" alt="{e(copy['opening_alt'])}" title="Quantum Deception - The Final Case" width="2560" height="1440" fetchpriority="high" decoding="async"></a>
<div class="story-snow" aria-hidden="true">{snow}</div></figure>
<div class="story-entry"><a class="button button-lime story-start" href="{route}#chapter-1">{e(copy['start'])}</a>
<button type="button" class="story-snow-toggle" data-story-snow-toggle data-label-on="{e(copy['snow_on'])}" data-label-off="{e(copy['snow_off'])}" aria-pressed="true" hidden>{e(copy['snow_on'])}</button></div>
<div class="story-toolbar"><a class="story-track-link" href="music-2026.html#quantum_deception">{e(copy['back'])}</a>
<nav class="story-language" aria-label="Language">{language_links}</nav>
<button type="button" class="story-print" data-story-print hidden>{e(copy['print'])}</button>
<div class="story-progress" role="progressbar" aria-label="{e(copy['progress'])}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><span></span></div></div>
<div class="story-layout"><aside class="story-sidebar"><details class="story-contents" open><summary>{e(copy['contents'])}</summary><nav aria-label="{e(copy['contents'])}">{toc}</nav></details></aside>
<article class="story-manuscript" aria-label="{e(title)}">{''.join(sections)}</article></div>
<section class="story-return"><h2>{e(copy['end_heading'])}</h2><p>{e(copy['end_copy'])}</p><a class="button button-outline" href="music-2026.html#quantum_deception">{e(copy['back'])}</a></section>
</main>'''
    return title, copy, body


def build_story_pages(root, page):
    """Use the shared site frame while keeping the Markdown as the source."""
    routes = []
    for language, route in ROUTES.items():
        title, copy, body = reading_page(root, language)
        page(route, title, copy['description'], body, 'music', 'story-reader-page',
             story=True, lang=copy['lang'], social_image=START_IMAGE)
        routes.append(route)
    return routes
