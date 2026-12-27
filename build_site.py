"""Génère les pages statiques à partir des actes et des fiches privées."""

from argparse import ArgumentParser
from collections import defaultdict
from datetime import date
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from unicodedata import normalize
from urllib.parse import urlparse

from pedigrees import (
    ADDITIONAL_NAME_READINGS, ADDITIONAL_PARENTS, ADDITIONAL_SIBLINGS, ADDITIONAL_SOURCES,
    BENICHOU_ADDRESSES, BIOGRAPHIES, CITY_ORDERS, DATE_LABELS, DISPLAY_NAMES,
    EQUIVALENTS, INDEXED_DEATHS, PEDIGREES, PROBABLE_NAME_SOURCES, PROFILE_NOTES,
    PUBLIC_SIBLINGS, RELATION_NOTES, UNCERTAIN_NAME_READINGS,
)


PROJECT = Path(__file__).resolve().parent
SALOMON_PHOTO = Path('images/salomon-sarfati.png')
BLIDA_MARKET_PHOTO = Path('images/blida-marche.jpg')
BLIDA_SQUARE_PHOTO = Path('images/blida-place-darmes.jpg')
MONTHS = 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()
BRANCH_NAMES = {'sarfati': 'Sarfati', 'benichou': 'Benichou'}
EVENTS = {'naissance': 'Naissance', 'mariage': 'Mariage', 'deces': 'Décès', 'sans-vie': 'Enfant déclaré sans vie'}
SIBLING_TYPES = {'sibling': 'Fratrie', 'half_sibling': 'Demi-fratrie'}
ANOM_SEARCH = 'https://recherche-bases-anom.culture.gouv.fr/rediffusion/search/search/form:etatcivilanom?page=1&size=20'


def read_yaml(paths):
    try:
        import yaml
    except ImportError:
        ruby = shutil.which('ruby')
        if not ruby:
            raise SystemExit('Le générateur requiert PyYAML ou Ruby.')
        script = (
            'paths = JSON.parse(STDIN.read); '
            'docs = paths.map { |path| YAML.safe_load(File.read(path), [Date, Time]) }; '
            'STDOUT.write(JSON.generate(docs))'
        )
        result = subprocess.run(
            [ruby, '--disable-gems', '-r', 'yaml', '-r', 'date', '-r', 'json', '-e', script],
            input=json.dumps([str(p) for p in paths]), text=True, capture_output=True, check=True,
        )
        return json.loads(result.stdout)
    return [yaml.safe_load(path.read_text(encoding='utf-8')) for path in paths]


def normalized(value):
    return ''.join(c for c in normalize('NFKD', value.lower()) if c.isalnum())


def spelling_key(name):
    # Les actes placent parfois le patronyme en tête. Les accents et les
    # particules restent significatifs, même si l’ordre des mots change.
    return tuple(sorted(normalize('NFC', name).casefold().split()))


def date_label(value):
    if not value:
        return ''
    try:
        event = date.fromisoformat(str(value))
    except ValueError:
        return str(value)
    day = '1er' if event.day == 1 else event.day
    return f'{day} {MONTHS[event.month - 1]} {event.year}'


def city(value):
    return value.split(',')[0].strip() if value else ''


def person_url(key):
    return 'personnes/' + '-'.join(part.lower() for part in key) + '.html'


def record_url(key):
    return 'actes/' + '-'.join(part.lower() for part in key) + '.html'


def link(url, label, *, classes=''):
    class_attr = f' class="{escape(classes, quote=True)}"' if classes else ''
    return f'<a{class_attr} href="{escape(url, quote=True)}">{escape(label)}</a>'


def element(label, content):
    return f'<section class="section"><h2>{escape(label)}</h2>{content}</section>' if content else ''


def list_items(lines):
    return '<ul>' + ''.join(f'<li>{line}</li>' for line in lines) + '</ul>' if lines else ''


def render_transcription(text):
    text = re.sub(r'^# [^\n]+\n+', '', text, count=1).strip()
    text = re.sub(r'`([^`\n]+)`', r'\1', text)
    text, _, footer = text.partition('\n## Notes de transcription\n')
    blocks = re.split(r'\n\s*\n', text.strip()) if text.strip() else []
    notes = []
    body_start = 0
    for block in blocks:
        label, separator, detail = block.partition(':')
        if separator and normalized(label) in {'statut', 'convention', 'conventions', 'perimetre', 'signatures', 'source', 'filiation'}:
            notes.append((label.strip(), detail.strip()))
        elif body_start == 0 and block.startswith(('Lecture humaine provisoire', 'Lecture visuelle indépendante provisoire')):
            status, period, convention = block.partition('. ')
            notes.append(('Statut', status + period.rstrip()))
            if convention:
                notes.append(('Convention', convention))
        else:
            break
        body_start += 1

    if footer.strip():
        for block in re.split(r'\n\s*\n', footer.strip()):
            label, separator, detail = block.partition(':')
            notes.append((label.strip(), detail.strip()) if separator else ('Note', block))

    def paragraph(block):
        if re.search(r'[א-ת]', block) and not re.search(r'[a-zA-Z]', block):
            return f'<p lang="he" dir="rtl">{escape(block)}</p>'
        return f'<p>{escape(block)}</p>'

    paragraphs = ''.join(paragraph(block) for block in blocks[body_start:])
    if not notes:
        return paragraphs
    def note_text(detail):
        # Allow HTTPS citations while keeping the rest of the note plain text.
        parts = []
        start = 0
        for match in re.finditer(r'\[([^\]\n]+)\]\((https://[^\s()]+)\)', detail):
            parts.extend((escape(detail[start:match.start()]), link(match[2], match[1])))
            start = match.end()
        return ''.join(parts) + escape(detail[start:])

    details = ''.join(f'<dt>{escape(label)}</dt><dd>{note_text(detail)}</dd>' for label, detail in notes)
    return paragraphs + f'<aside class="transcription-notes" aria-label="Notes de transcription"><dl>{details}</dl></aside>'


def page(title, content, prefix=''):
    back = link(prefix + 'index.html', 'Retour à l’arbre', classes='button button-back') if prefix else ''
    navigation = f'  <nav class="wrap back" aria-label="Navigation">{back}</nav>\n' if back else ''
    return f'''<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} · Famille Sarfati–Benichou</title>
  <link rel="stylesheet" href="{prefix}style.css">
</head>
<body>
{navigation}  {content}
</body>
</html>
'''


class FamilySite:
    def __init__(self, research, catalogues):
        self.research = research
        self.people = {}
        self.sources = {}
        self.source_paths = {}
        self.archive_lookup = {}
        self.parent_links = defaultdict(list)
        self.child_links = defaultdict(list)
        self.addresses = defaultdict(list)
        self.public = set()
        self.used_sources = set()

        catalog_paths = [research / branch / 'source-catalog.yaml' for branch in PEDIGREES]
        for branch, catalog in zip(PEDIGREES, read_yaml(catalog_paths)):
            info = json.loads((research / branch / 'people-data.json').read_text(encoding='utf-8'))
            people = info['people'] if isinstance(info, dict) else info
            entries = catalog['sources'] if isinstance(catalog, dict) else catalog
            self.people.update({(branch, person['id']): person for person in people})
            self.source_paths.update({(branch, act['id']): research / branch / act['path'] for act in entries})
            self.public.update((branch, pid) for pid in set(PEDIGREES[branch].values()) | set(PUBLIC_SIBLINGS[branch]))
            for position, pid in PEDIGREES[branch].items():
                if position == 1:
                    continue
                parent = (branch, pid)
                child = (branch, PEDIGREES[branch][position // 2])
                status = RELATION_NOTES.get(branch, {}).get(position)
                self.parent_links[child].append((parent, status))
                self.child_links[parent].append((child, status))

        for child, parent_ids in ADDITIONAL_PARENTS.items():
            for pid in parent_ids:
                parent = (child[0], pid)
                self.parent_links[child].append((parent, None))
                self.child_links[parent].append((child, None))

        for positions, event_date, place, context, source in BENICHOU_ADDRESSES:
            for position in positions:
                key = ('benichou', PEDIGREES['benichou'][position])
                self.addresses[key].append({'place': place, 'date': event_date, 'context': context, 'source': source})

        if catalogues:
            for name in ('alger', 'blida', 'medea', 'oran', 'sidi-bel-abbes', 'tlemcen'):
                path = catalogues / f'{name}.jsonl'
                if not path.is_file():
                    continue
                for line in path.read_text(encoding='utf-8').splitlines():
                    if not line.strip():
                        continue
                    entry = json.loads(line)
                    key = (normalized(entry['municipality']), int(entry['year']), normalized(entry['record_type']))
                    self.archive_lookup[key] = entry['catalogue_url']

        references = set().union(*(self.references(key) for key in self.public))
        ordered = sorted(references)
        documents = read_yaml([self.source_paths[key] / 'metadata.yaml' for key in ordered])
        for key, metadata in zip(ordered, documents):
            if not metadata['scans']:
                raise ValueError(f'{key} : dossier sans numérisation')
            self.sources[key] = metadata

    def occurrences(self, key):
        branch, pid = key
        for related in (pid, *EQUIVALENTS.get(branch, {}).get(pid, ())):
            yield self.people[branch, related]

    def name(self, key):
        return DISPLAY_NAMES.get(key, self.people[key]['preferred_name'])

    def observations(self, key, field):
        return [value for record in self.occurrences(key) for value in record[field]]

    def event(self, key, kind):
        events = [record[kind] for record in self.occurrences(key)]
        claims = [claim for event in events for claim in event.get('assertions', [])]
        value = next((event['date'] for event in events if event.get('date')), None)
        location = next((event['place'] for event in events if event.get('place')), None)
        if kind == 'death' and not value and key in INDEXED_DEATHS:
            indexed = INDEXED_DEATHS[key]
            return date_label(indexed['date']), indexed['place']
        location = location or next((claim['place'] for claim in claims if claim.get('place')), None)
        years = sorted({str(claim['year']) for claim in claims if claim.get('year') and claim.get('status') == 'Confirmed'})
        ranges = [claim['year_range'] for claim in claims if claim.get('year_range') and claim.get('status') in {'Confirmed', 'Probable'}]
        before = next((claim['before'] for claim in claims if claim.get('before')), None)
        text = DATE_LABELS.get((*key, kind)) or date_label(value)
        if not text and len(years) == 1:
            text = years[0]
        if not text and ranges:
            text = f'vers {ranges[0][0]}–{ranges[0][-1]}'
        if not text and before:
            text = f'avant le {date_label(before)}'
        if text and any(claim.get('date') == value and claim.get('status') == 'Probable' for claim in claims if value):
            text += ' (probable)'
        return text, city(location)

    def source_ref(self, branch, record):
        return record.get('source_collection', branch), record.get('source')

    def marriages(self, key):
        marriages = {}
        for relation in self.observations(key, 'relationships'):
            if relation['type'] != 'spouse' or relation['status'] not in {'Confirmed', 'Probable'}:
                continue
            if not relation.get('date') and not relation.get('place'):
                continue
            relative = (relation.get('collection', key[0]), relation['person'])
            source = self.source_ref(key[0], relation)
            identity = (relative, relation.get('date'))
            current = marriages.get(identity)
            if not current or (source in self.sources and self.kind(source) == 'mariage'):
                marriages[identity] = (relative, relation, source)
        return marriages.values()

    def siblings(self, key):
        relations = self.observations(key, 'relationships')
        relatives = {(key[0], pid): ('sibling', None) for pid in ADDITIONAL_SIBLINGS.get(key, ())}
        for relation in relations:
            if relation['type'] not in SIBLING_TYPES or relation['status'] not in {'Confirmed', 'Probable'}:
                continue
            relative = (relation.get('collection', key[0]), relation['person'])
            if relative in self.public:
                status = 'Probable' if relation['status'] == 'Probable' else None
                relatives[relative] = (relation['type'], status)
        return sorted(relatives.items(), key=lambda item: (self.people[item[0]]['birth'].get('date') or '', self.name(item[0])))

    def name_readings(self, key):
        branch = key[0]
        people = [(branch, record, False) for record in self.occurrences(key)]
        for assessment in self.people[key].get('identity_assessments', []):
            candidate = (assessment.get('collection', branch), assessment.get('candidate'))
            if assessment.get('status') == 'Probable' and candidate in self.people:
                people.append((candidate[0], self.people[candidate], True))

        for collection, record, probable_match in people:
            for claim in record['names']:
                source = self.source_ref(collection, claim)
                if source not in self.source_paths or claim['status'] not in {'Confirmed', 'Probable', 'Possible'}:
                    continue
                spelling = claim['full_name']
                # Les précisions éditoriales des intitulés servent à distinguer les homonymes.
                given, surname = claim.get('given'), claim.get('surname')
                bare_name, suffix, _ = spelling.partition(' (')
                if suffix and spelling == record['preferred_name'] and bare_name in {self.name(key), f'{given} {surname}'}:
                    spelling = bare_name
                labels = []
                if probable_match or source[1] in PROBABLE_NAME_SOURCES.get(key, ()):
                    labels.append('Rapprochement probable')
                if claim['status'] == 'Possible' or (*source, spelling) in UNCERTAIN_NAME_READINGS:
                    labels.append('Lecture à vérifier')
                elif claim['status'] == 'Probable' and not labels:
                    labels.append('Probable')
                yield spelling, source, ' · '.join(labels)

        for spelling, source, label in ADDITIONAL_NAME_READINGS.get(key, ()):
            yield spelling, (branch, source), label

    def references(self, key):
        branch = key[0]
        refs = {(branch, source) for source in ADDITIONAL_SOURCES.get(key, ())}
        refs.update(source for _, source, _ in self.name_readings(key))
        refs.update(self.source_ref(branch, item) for item in self.addresses[key])
        for person in self.occurrences(key):
            refs.update((branch, source) for source in person.get('sources', []))
            for field in ('names', 'occupations', 'residences'):
                refs.update(self.source_ref(branch, item) for item in person[field])
            for field in ('birth', 'death'):
                refs.update(self.source_ref(branch, item) for item in person[field].get('assertions', []))
            for relation in person['relationships']:
                if relation.get('status') in {'Confirmed', 'Probable'} and relation['type'] in {'father', 'mother', 'spouse'}:
                    refs.add(self.source_ref(branch, relation))
        return refs & self.source_paths.keys()

    def event_sources(self, key):
        direct = set()
        for field, kind in (('birth', 'naissance'), ('death', 'deces')):
            types = {kind, 'sans-vie'} if field == 'birth' else {kind}
            for person in self.occurrences(key):
                for claim in person[field].get('assertions', []):
                    source = self.source_ref(key[0], claim)
                    if source in self.sources and self.kind(source) in types:
                        direct.add(source)
        for relation in self.observations(key, 'relationships'):
            source = self.source_ref(key[0], relation)
            if relation['type'] == 'spouse' and source in self.sources and self.kind(source) == 'mariage':
                direct.add(source)
        return direct

    def kind(self, key):
        record = self.sources[key]
        label = normalized(record.get('event_type') or record['event'])
        return next((kind for kind in EVENTS if label == normalized(kind)), label)

    def record_label(self, key):
        metadata = self.sources[key]
        surnames = ' et '.join(metadata.get('surnames') or ())
        number = metadata.get('act_number')
        title = EVENTS.get(self.kind(key), 'Acte d’état civil')
        return ' · '.join(str(item) for item in (title, surnames, city(metadata.get('place')), metadata['year'], f'n° {number}' if number and number != 'inconnu' else '') if item)

    def archive_links(self, key):
        record = self.sources[key]
        known = {}
        for field in ('archive_url', 'source_url', 'anom_url', 'geneanet_url', 'register_url', 'candidate_archive_url'):
            value = record.get(field)
            if not value or urlparse(value).scheme != 'https':
                continue
            host = urlparse(value).hostname or ''
            if host.endswith('.geneanet.org'):
                label = {'register_url': 'Registre sur Geneanet', 'candidate_archive_url': 'Vue Geneanet à vérifier'}.get(field, 'Acte sur Geneanet')
                if field == 'register_url' and record.get('register_metadata_verified') is False:
                    label = 'Registre Geneanet à vérifier'
            elif host.endswith('.culture.gouv.fr'):
                label = 'Acte aux ANOM'
            else:
                continue
            known.setdefault(value, label)
        commune = normalized(city(record.get('place')))
        year = int(record['year'])
        kind = normalized(EVENTS.get(self.kind(key), ''))
        catalogue = self.archive_lookup.get((commune, year, kind)) or self.archive_lookup.get((commune, year, 'tousactes'))
        if catalogue:
            known.setdefault(catalogue, 'Recherche par commune et année aux ANOM')
        elif not any('ANOM' in label for label in known.values()):
            known[ANOM_SEARCH] = 'Rechercher aux ANOM'
        if related := record.get('corroborating_anom_url'):
            address = urlparse(related)
            if address.scheme == 'https' and (address.hostname or '').endswith('.culture.gouv.fr'):
                known[related] = 'Acte de mariage cité dans les notes (ANOM)'
        return known

    def source_link(self, key, text):
        if key not in self.sources:
            return escape(text)
        self.used_sources.add(key)
        return link('../' + record_url(key), text)

    def life_cities(self, key):
        places = [self.event(key, kind)[1] for kind in ('birth', 'death')]
        places += [city(relation.get('place')) for _, relation, _ in self.marriages(key)]
        for residence in self.residences(key):
            place = residence['place']
            if ',' in place:
                parts = [part.strip() for part in place.split(',') if part.strip() != 'Algérie']
                if parts:
                    places.append(parts[-1])
        cities = dict.fromkeys(place for place in places if place and not any(c.isdigit() for c in place))
        order = {place: position for position, place in enumerate(CITY_ORDERS.get(key, ()))}
        return sorted(cities, key=lambda place: order.get(place, len(order)))

    def card(self, key, status=None):
        date_rows = []
        for field, label, sign in (('birth', 'Naissance', '°'), ('death', 'Décès', '†')):
            text, _ = self.event(key, field)
            value = escape(text) if text else '<span class="muted">date inconnue</span>'
            date_rows.append(
                f'<span class="card-event"><span class="event-sign" aria-hidden="true">{sign}</span>'
                f'<span><span class="visually-hidden">{label} </span>{value}</span></span>'
            )
        cities = ', '.join(self.life_cities(key))
        badge = f'<span class="status">{escape(status)}</span>' if status else ''
        places = f'<span class="cities">{escape(cities)}</span>' if cities else ''
        return (
            f'<a class="card{" uncertain" if status else ""}" href="{person_url(key)}">'
            f'<strong>{escape(self.name(key))}</strong>{badge}{"".join(date_rows)}{places}</a>'
        )

    def ancestry(self, branch, position):
        pedigree = PEDIGREES[branch]
        key = (branch, pedigree[position])
        status = RELATION_NOTES.get(branch, {}).get(position)
        parents = [self.ancestry(branch, n) for n in (2 * position, 2 * position + 1) if n in pedigree]
        children = f'<ul class="parents">{"".join(parents)}</ul>' if parents else ''
        return f'<li class="lineage"><div class="node">{self.card(key, status)}</div>{children}</li>'

    def shared_ancestry(self, branch, positions):
        # Une feuille occupe quatre rangées égales. Les centres, y compris
        # ceux des cartes partagées, tombent ainsi sur des lignes de la grille.
        rows = defaultdict(list)
        leaves = 0

        def place(position):
            nonlocal leaves
            ancestors = [place(n) for n in (2 * position, 2 * position + 1) if n in positions]
            if ancestors:
                start, end = ancestors[0][0], ancestors[-1][1]
            else:
                start = end = 4 * leaves + 3
                leaves += 1
            rows[positions[position]].append((start + end) // 2)
            return start, end

        place(1)
        centers = {person: (min(values) + max(values)) // 2 for person, values in rows.items()}
        cards = []
        families = defaultdict(set)
        for position, person in positions.items():
            parents = tuple(positions[n] for n in (2 * position, 2 * position + 1) if n in positions)
            if parents:
                families[parents].add(person)
        for person in dict.fromkeys(positions.values()):
            pid, generation, status = person
            center = centers[person]
            parent_names = [self.name((branch, parent[0])) for family, children in families.items() if person in children for parent in family]
            context = f'<span class="visually-hidden">Parents de {escape(self.name((branch, pid)))} : {escape(", ".join(parent_names))}.</span>' if parent_names else ''
            cards.append(f'<li class="tree-grid-node" style="grid-column:{2 * generation + 1};grid-row:{center - 2}/{center + 2}">{self.card((branch, pid), status)}{context}</li>')

        connectors = []
        for parents, children in families.items():
            column = 2 * parents[0][1]
            shared = ' tree-link-shared' if len(children) > 1 else ''
            child_rows = sorted({centers[child] for child in children})
            parent_rows = sorted({centers[parent] for parent in parents})
            start, end = min(child_rows + parent_rows), max(child_rows + parent_rows)
            if start != end:
                connectors.append(f'<li class="tree-link tree-link-spine{shared}" aria-hidden="true" style="grid-column:{column};grid-row:{start}/{end}"></li>')
            for side, endpoints in (('child', child_rows), ('parent', parent_rows)):
                for row in endpoints:
                    connectors.append(f'<li class="tree-link tree-link-{side}{shared}" aria-hidden="true" style="grid-column:{column};grid-row:{row}"></li>')

        generations = max(person[1] for person in positions.values())
        layout = f'grid-template-columns:repeat({generations},var(--card) var(--connector)) var(--card);grid-template-rows:repeat({4 * leaves},1fr)'
        return f'<ul class="tree tree-grid" style="{layout}">{"".join(cards)}{"".join(connectors)}</ul>'

    def home(self):
        couple = ''.join(self.card((branch, PEDIGREES[branch][1])) for branch in PEDIGREES)
        nav = ''.join(
            link('#' + branch, f'Branche {name}', classes='button button-branch')
            for branch, name in BRANCH_NAMES.items()
        )
        sections = []
        for branch, name in BRANCH_NAMES.items():
            positions = {
                n: (pid, n.bit_length() - 1, RELATION_NOTES.get(branch, {}).get(n))
                for n, pid in PEDIGREES[branch].items()
            }
            shared = len(positions) != len(set(positions.values()))
            tree = self.shared_ancestry(branch, positions) if shared else f'<ul class="tree">{self.ancestry(branch, 1)}</ul>'
            sections.append(f'''<section id="{branch}" class="branch">
  <h2>Branche {name}</h2>
  <p class="tree-scroll-hint{' hint-shared' if shared else ''}">Faites défiler l’arbre horizontalement pour voir les autres générations.</p>
  <div class="tree-scroll" role="region" aria-label="Arbre de la branche {name}" tabindex="0">
    {tree}
  </div>
</section>''')
        return page('Arbre familial', f'''<header class="masthead">
  <div class="wrap masthead-layout">
    <div class="masthead-intro">
      <p class="eyebrow">Arbre familial</p>
      <h1>Famille <span>Sarfati–Benichou</span></h1>
      <p class="descendants">5 enfants <span class="divider" aria-hidden="true">·</span> 10 petits-enfants <span class="divider divider-wide" aria-hidden="true">·</span> <span class="great-grandchildren">plusieurs arrière-petits-enfants</span></p>
      <nav class="branches" aria-label="Branches de l’arbre">{nav}</nav>
    </div>
    <figure class="family-photo">
      <img src="{SALOMON_PHOTO.as_posix()}" width="922" height="644" alt="Photographie en noir et blanc d’une cérémonie.">
      <figcaption>Le rabbin Salomon Sarfati (gauche)<br>synagogue de Blida, 1952</figcaption>
    </figure>
    <div class="couple">{couple}</div>
  </div>
</header>
<main class="wrap home">
  <p class="legend">° Naissance · † Décès. Le contour en pointillés signale un lien ou une identité à confirmer.</p>
  {''.join(sections)}
  <section id="blida" class="archive-views" aria-labelledby="blida-heading">
    <h2 id="blida-heading">Blida autrefois</h2>
    <div class="archive-grid">
      <figure class="archive-card">
        <a href="{BLIDA_MARKET_PHOTO.as_posix()}" aria-label="Agrandir la vue du marché de Blida">
          <img src="{BLIDA_MARKET_PHOTO.as_posix()}" width="1024" height="757" loading="lazy" alt="Passants et animaux sous les arbres du marché de Blida.">
        </a>
        <figcaption>
          <strong>Le marché de Blida</strong>
          <span>Vers 1890–1900 · Photochrome de Photoglob Zürich</span>
          <a href="https://www.loc.gov/pictures/resource/ppmsc.05567/">Library of Congress · LC-DIG-ppmsc-05567</a>
        </figcaption>
      </figure>
      <figure class="archive-card">
        <a href="{BLIDA_SQUARE_PHOTO.as_posix()}" aria-label="Agrandir la vue de la place d’Armes">
          <img src="{BLIDA_SQUARE_PHOTO.as_posix()}" width="1320" height="980" loading="lazy" alt="Photographie d’album montrant un palmier au milieu d’un bassin, sur la place d’Armes.">
        </a>
        <figcaption>
          <strong>La place d’Armes</strong>
          <span>Vers 1880–1900 · Photographie attribuée à Étienne Neurdein</span>
          <a href="https://id.rijksmuseum.nl/200344329">Rijksmuseum · RP-F-F01088-U</a>
        </figcaption>
      </figure>
    </div>
  </section>
</main>''')

    def relative_link(self, key, status):
        relation = link('../' + person_url(key), self.name(key))
        return relation + (f' <span class="status">{escape(status)}</span>' if status else '')

    def timeline(self, key):
        rows = []
        for field, label in (('birth', 'Naissance'), ('death', 'Décès')):
            event = self.event(key, field)
            if any(event):
                if self.people[key][field].get('event_type') == 'delivery_without_life':
                    label = 'Enfant déclaré sans vie'
                rows.append(f'<dt>{label}</dt><dd>{escape(" · ".join(filter(None, event)))}</dd>')
        for spouse, relation, source in sorted(self.marriages(key), key=lambda item: item[1].get('date') or ''):
            display = self.relative_link(spouse, None) if spouse in self.public else escape(self.name(spouse))
            details = ' · '.join(filter(None, (date_label(relation.get('date')), city(relation.get('place')))))
            if 'marginal' in relation.get('evidence_type', ''):
                details += ' · mention marginale'
            elif relation['status'] == 'Probable':
                details += ' · probable'
            rows.append(f'<dt>Mariage</dt><dd>{display} · {self.source_link(source, details.strip(" ·"))}</dd>')
        return '<dl class="timeline">' + ''.join(rows) + '</dl>' if rows else ''

    def occupation_list(self, key):
        facts = defaultdict(set)
        for item in self.observations(key, 'occupations'):
            if item.get('value'):
                facts[item['value']].add(str(item['date'])[:4] if item.get('date') else '')
        lines = []
        for value, dates in facts.items():
            years = ', '.join(sorted(filter(None, dates)))
            suffix = f' <span class="muted">({escape(years)})</span>' if years else ''
            lines.append(escape(value) + suffix)
        return list_items(lines)

    def residences(self, key):
        edited = self.addresses[key]
        edited_sources = {self.source_ref(key[0], item) for item in edited}
        originals = [item for item in self.observations(key, 'residences') if self.source_ref(key[0], item) not in edited_sources]
        return sorted(edited + originals, key=lambda item: str(item.get('date') or ''))

    def address_list(self, key):
        entries = {}
        for item in self.residences(key):
            source = self.source_ref(key[0], item)
            details = ' · '.join(filter(None, (date_label(item.get('date')), item.get('context'))))
            text = escape(item['place'])
            if details:
                text += f' <span class="muted">· {self.source_link(source, details)}</span>'
            entries[text] = None
        return list_items(list(entries))

    def name_variant_list(self, key):
        forms = {}
        for spelling, source, qualifier in self.name_readings(key):
            _, citations = forms.setdefault(spelling_key(spelling), (spelling, {}))
            citations[source, qualifier] = None
        heading = spelling_key(self.name(key))
        if not forms or forms.keys() == {heading}:
            return ''

        items = []
        for _, (spelling, citations) in sorted(forms.items(), key=lambda entry: entry[0] != heading):
            sources = []
            for source, qualifier in sorted(citations, key=lambda item: (self.sources[item[0]]['year'], item)):
                reference = self.source_link(source, self.record_label(source))
                status = f' <span class="status">({escape(qualifier)})</span>' if qualifier else ''
                sources.append(reference + status)
            items.append(f'<li><strong>{escape(spelling)}</strong>{list_items(sources)}</li>')
        return '<ul class="name-variants">' + ''.join(items) + '</ul>'

    def profile(self, key):
        name = self.name(key)
        bio = BIOGRAPHIES.get(key)
        if bio:
            intro = f'<p class="lede">{escape(bio)}</p>'
        else:
            intro = ''
        parents = list_items([self.relative_link(relative, status) for relative, status in dict.fromkeys(self.parent_links[key])])
        descendants = list_items([self.relative_link(relative, status) for relative, status in dict.fromkeys(self.child_links[key])])
        siblings = []
        for relative, (kind, status) in self.siblings(key):
            siblings.append(f'{self.relative_link(relative, status)} <span class="muted">· {SIBLING_TYPES[kind]}</span>')
        siblings_section = f'<details class="section"><summary>Frères et sœurs</summary>{list_items(siblings)}</details>' if siblings else ''
        chapters = self.timeline(key)
        chapters += element('Graphies dans les actes', self.name_variant_list(key))
        chapters += element('Parents', parents)
        chapters += element('Descendance dans l’arbre', descendants)
        chapters += element('Métiers', self.occupation_list(key))
        chapters += element('Adresses et lieux relevés', self.address_list(key))
        chapters += siblings_section
        if note := PROFILE_NOTES.get(key):
            parts = []
            start = 0
            for match in re.finditer(r'\[([^\]\n]+)\]\((S\d{4})\)', note):
                parts.append(escape(note[start:match.start()]))
                parts.append(self.source_link((key[0], match[2]), match[1]))
                start = match.end()
            parts.append(escape(note[start:]))
            chapters += element('Note de lecture', '<p>' + ''.join(parts) + '</p>')
        if indexed := INDEXED_DEATHS.get(key):
            reference = f"{indexed['district']} · {indexed['date'][:4]} · acte n° {indexed['act']}"
            index_link = link(indexed['url'], 'Relevé Insee sur Acte-Décès')
            chapters += element('Référence du décès', f'<p>{escape(reference)} · {index_link}</p>')

        references = self.references(key)
        direct = self.event_sources(key) & references
        for label, sources in (('Actes de la personne', direct), ('Autres actes cités', references - direct)):
            ordered = sorted(sources, key=lambda source: (self.sources[source]['year'], source))
            chapters += element(label, list_items([self.source_link(source, self.record_label(source)) for source in ordered]))
        return page(name, f'<main class="wrap reading"><h1>{escape(name)}</h1>{intro}{chapters}</main>', '../')

    def record(self, key, output):
        directory = self.source_paths[key]
        metadata = self.sources[key]
        title = self.record_label(key)
        scans = []
        files = sorted(metadata['scans'], key=lambda entry: entry.get('scan_order', entry.get('order', 0)))
        for index, item in enumerate(files, 1):
            name = item['filename']
            image = directory / name
            digest = sha256(image.read_bytes()).hexdigest()
            if digest != item['sha256']:
                raise ValueError(f'Empreinte du scan différente : {image}')
            asset = 'scans/' + digest + image.suffix.lower()
            target = output / asset
            if not target.exists():
                shutil.copyfile(image, target)
            address = '../' + asset
            scans.append(f'''<figure>
  <a href="{address}" aria-label="Agrandir la vue {index}"><img src="{address}" loading="lazy" alt="Vue {index} de l’acte numérisé"></a>
  <figcaption><a class="button" href="{address}" download="{escape(name, quote=True)}">Télécharger la vue {index}</a></figcaption>
</figure>''')

        transcription = render_transcription((directory / 'transcription.md').read_text(encoding='utf-8'))
        archive_links = list_items([link(url, label) for url, label in self.archive_links(key).items()])
        images_link = link('#images', 'Voir les images', classes='button')
        transcription_link = link('#transcription', 'Lire la transcription', classes='button')
        return page(title, f'''<main class="wrap reading record">
  <h1>{escape(title)}</h1>
  <nav class="record-nav" aria-label="Sur cette page">{images_link}{transcription_link}</nav>
  {element('Consulter les archives en ligne', archive_links)}
  <section class="section" id="images"><h2>Images de l’acte</h2>{''.join(scans)}</section>
  <section class="section transcription" id="transcription"><h2>Transcription</h2>{transcription}</section>
</main>''', '../')

    def build(self, output):
        for folder in ('personnes', 'actes', 'scans'):
            (output / folder).mkdir(parents=True)
        (output / SALOMON_PHOTO.parent).mkdir()
        for image in (SALOMON_PHOTO, BLIDA_MARKET_PHOTO, BLIDA_SQUARE_PHOTO):
            shutil.copyfile(PROJECT / image, output / image)
        (output / '.nojekyll').touch()
        shutil.copyfile(PROJECT / 'style.css', output / 'style.css')
        (output / 'index.html').write_text(self.home(), encoding='utf-8')
        for key in sorted(self.public):
            (output / person_url(key)).write_text(self.profile(key), encoding='utf-8')
        for key in sorted(self.used_sources):
            (output / record_url(key)).write_text(self.record(key, output), encoding='utf-8')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--research', type=Path, required=True, help='Dossier de recherche privé')
    parser.add_argument('--catalogues', type=Path, help='Catalogues municipaux ANOM facultatifs')
    args = parser.parse_args()
    site = FamilySite(args.research.resolve(), args.catalogues.resolve() if args.catalogues else None)
    published = PROJECT / 'docs'
    if published.exists() and not (published / '.nojekyll').is_file():
        raise SystemExit(f'Dossier de sortie non reconnu : {published}')
    with TemporaryDirectory(prefix='.build-', dir=PROJECT) as temporary:
        work = Path(temporary)
        site.build(work / 'docs')
        if published.exists():
            published.rename(work / 'previous')
        try:
            (work / 'docs').rename(published)
        except OSError:
            if (work / 'previous').exists():
                (work / 'previous').rename(published)
            raise
    scans = len(list((published / 'scans').iterdir()))
    print(f'{len(site.public)} fiches · {len(site.used_sources)} actes · {scans} images')


if __name__ == '__main__':
    main()
