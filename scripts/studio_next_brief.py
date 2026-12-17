"""Discover signals and prepare four source-bound scripts for a new studio edition."""
import argparse
from contextlib import closing
from datetime import date, datetime
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

from scripts import beauty_production, capacity_15b, content_strategy, daily_editorial, editorial_research
from scripts.daily_15n_access import known_free_key
from scripts.instagram_publish import json_write
from scripts.provider_budget import Budget
from scripts.studio_schedule import FALLBACK_MODEL, FALLBACK_VOICES, ISTANBUL, PILOT_TOPICS, SPARE, VOICES, slots
from scripts import studio_schedule
from scripts import yazgi_voice
from scripts.voice_capacity_15g import take

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def excluded_topics(ledger, extra=()):
    ids = {topic for topic, _ in PILOT_TOPICS.values()}
    ids.update(extra)
    ids.add(daily_editorial.APPROVED_PIRI)
    ids.update(read(ROOT / 'data/capacity_15g_input.json')['plans'])
    if ledger is not None and ledger.is_file():
        with closing(sqlite3.connect(ledger.resolve().as_uri() + '?mode=ro', uri=True)) as db:
            for (item,) in db.execute("SELECT DISTINCT item FROM delivery WHERE slot LIKE 'reel-%'"):
                ids.add(json.loads(item)['topic_id'])
    return ids


def pick_rows(day, research, exclusions, previous, failed=()):
    history = [row for row in read(ROOT / 'data/topics.json') if row.get('narration') and row.get('sources')]
    score = content_strategy.score_ideas(research, previous)
    ranking = {row['id']: i for i, row in enumerate(score)}
    # Topics whose Reel already failed its checks in an earlier edition go to the back of the line.
    history.sort(key=lambda row: (row['id'] in failed, ranking.get(row['id'], len(ranking))))
    beauty = [beauty_production.load_topic(key) for key in read(beauty_production.CATALOG)['topics']]
    terms = set(daily_editorial.normalized(' '.join(row['title'] for row in research['trends'])).split())
    beauty.sort(key=lambda row: (row['id'] in failed,
                                 -len(terms & set(daily_editorial.normalized(row['title']).split()))))
    briefs = {}
    for brand, rows in (('tarih', history), ('bakim', beauty)):
        if brand in studio_schedule.paused_brands():
            continue  # Stopped by the owner (config/studio_paused_brands.json): no scripts, no voices.
        # Two Reels plus a spare that replaces a primary Reel failing its checks.
        selected = [row for row in rows if row['id'] not in exclusions][:3]
        if len(selected) < 2:
            raise ValueError(f'{brand}: two distinct source-backed candidates are required')
        briefs[brand] = []
        for index, row in enumerate(selected, 1):
            slot = f'reel-{index}' if index <= 2 else SPARE
            extra = {}
            if brand == 'bakim':
                beauty_production.make_plan(row)  # Validates every beat against its approved source list.
                script = '\n'.join(beat['text'] for beat in row['beats'])
                extra['headings'] = [beat.get('heading') or '' for beat in row['beats']]
                if not all(extra['headings']):
                    del extra['headings']
                extra['keywords'] = []  # Catalog categories are ASCII slugs; use the brand's Turkish tags.
            else:
                script = '\n'.join(row['narration'])
                extra.update(place=row.get('scope_label') or row.get('title'), era=row.get('era'),
                             keywords=row.get('instagram_keywords') or [])
            briefs[brand].append({'topic_id': row['id'], 'title': row['title'], 'voice': VOICES[brand],
                                  'sources': row['sources'], 'script': script, 'slot': slot, **extra,
                                  'planned': {platform: slots(day, brand, platform)[slot][0].isoformat()
                                              for platform in ('instagram', 'facebook')} if slot != SPARE else {}})
    return briefs


def prepare(day, output, ledger, exclude=(), failed=()):
    output.mkdir(parents=True, exist_ok=True)
    path = output / 'BRIEFS.json'
    if path.exists():
        prior = read(path)
        if prior['edition'] != day.isoformat():
            raise ValueError('The directory belongs to a different studio edition')
        return prior
    research = editorial_research.collect_public_research(read(ROOT / 'config/research_sources.json'))
    previous = content_strategy.load_learning(ROOT / 'data/performance.jsonl')
    briefs = pick_rows(day, research, excluded_topics(ledger, exclude), previous, set(failed))
    json_write(output / 'RESEARCH.json', research)
    receipt = {'edition': day.isoformat(), 'prepared_at': datetime.now(ISTANBUL).isoformat(), 'briefs': briefs,
               'research_counts': research['evidence_counts'], 'research_failures': len(research['errors']),
               'source_claim_review': 'pending', 'voice_calls': 0, 'finished_media': 0}
    json_write(path, receipt)
    return receipt


def narrate(brief, output, quota, *, retry_duration=True):
    output.mkdir(parents=True, exist_ok=True)
    quota.parent.mkdir(parents=True, exist_ok=True)
    path = output / 'TTS_REPORT.json'
    prior = read(path) if path.exists() else {}
    finished = {row['id']: row for row in prior.get('takes', []) if row['status'] == 'recorded'}
    approved = bool(known_free_key())
    report = {'edition': brief['edition'], 'free_project_confirmation':
              'owner_verified_and_runner_matched' if approved else 'unverified', 'takes': []}
    budget = Budget(quota)
    # Every primary narration is recorded before any spare, so spares never take a primary's quota.
    queue = sorted(((brand, reel) for brand, reels in brief['briefs'].items() for reel in reels),
                   key=lambda pair: pair[1].get('slot') == SPARE)
    for brand, reel in queue:
        key = reel['topic_id']
        wav = output / f'{key}.wav'
        cached = finished.get(key)
        signature = sha256(reel['script'].encode()).hexdigest()
        if cached and wav.is_file() and (cached['script_sha256'], cached['audio_sha256']) == (
                signature, capacity_15b.digest(wav)) and (cached['voice'] == VOICES[brand] or (
                cached.get('model') == FALLBACK_MODEL and cached['voice'] == FALLBACK_VOICES.get(brand))):
            report['takes'].append({**cached, 'api_calls': 0, 'reused': True})
        elif not approved:
            report['takes'].append({'id': key, 'status': 'free_project_or_quota_unavailable', 'api_calls': 0})
        else:
            topic = {'id': key, 'brand': brand, 'beats': [{'text': line} for line in reel['script'].splitlines()]}
            tempo = max(95, min(158, round(len(reel['script'].split()) * 60 / 68)))
            measured = take(topic, budget, output, target_seconds=68, tempo_wpm=tempo)
            report['takes'].append(measured)
            if retry_duration and 'rejected_seconds' in measured:
                revised = max(95, min(158, round(tempo * measured['rejected_seconds'] / 68)))
                measured = take(topic, budget, output, target_seconds=68, tempo_wpm=revised)
                report['takes'].append(measured)
            if measured['status'] in {'provider_quota', 'local_quota'} or measured['http_status'] in {401, 403}:
                approved = False
        if (brand in FALLBACK_VOICES and not any(row['id'] == key and row['status'] == 'recorded'
                                                  for row in report['takes'])):
            # Owner-approved backup narrator: only when Charon could not be recorded for this Reel.
            if yazgi_voice.available():
                report['takes'].append(yazgi_voice.record(key, brand, reel['script'], output))
            else:
                report['takes'].append({'id': key, 'status': 'fallback_unavailable', 'api_calls': 0})
        json_write(path, report)
    return report


def revise_short_takes(brief, output):
    additions = {
        'cilt-bariyeri-katmanlari': ('aad-dry', 6, 'Havluyla sertçe ovalamak yerine cildin suyunu temiz bir havluyla hafifçe almak da aynı bakım önerisinin bir parçası.'),
        'nazik-sac-bakimi': ('aad-hair', 3, 'Aynı rehber, her şampuanlamadan sonra saç kremi kullanmayı saçın yıkama sonrası bakımına eklemeyi öneriyor.'),
    }
    path = output / 'voices' / 'TTS_REPORT.json'
    old = read(path)
    if old['edition'] != brief['edition'] or old['free_project_confirmation'] != 'owner_verified_and_runner_matched':
        raise ValueError('The archived free-project receipt is required for this recovery')
    if {row['id'] for row in old['takes'] if row['status'] == 'recorded'} != {row['topic_id'] for row in brief['briefs']['tarih']}:
        raise ValueError('The history narrator takes must already be recorded')
    if {row['topic_id'] for row in brief['briefs']['bakim']} != additions.keys():
        raise ValueError('This recovery is limited to the two measured beauty scripts')
    for row in brief['briefs']['bakim']:
        source, index, statement = additions[row['topic_id']]
        unsuccessful = [take for take in old['takes'] if take['id'] == row['topic_id']]
        if (source not in row['sources'] or len(unsuccessful) != 2
                or any(take['status'] != 'duration_out_of_range' or take.get('rejected_seconds', 60) >= 60 for take in unsuccessful)):
            raise ValueError('Only a documented short narration may be revised')
        lines = row['script'].splitlines()
        lines[index] += ' ' + statement
        row['script'] = '\n'.join(lines)
        row['duration_recovery_source'] = row['sources'][source]
    json_write(output / 'BRIEFS_REVISED.json', brief)
    return brief


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--date', type=date.fromisoformat, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--ledger', type=Path)
    parser.add_argument('--voice-quota', type=Path, help='Opt into the verified free narrator project and use this persistent quota ledger')
    parser.add_argument('--recover-short-takes', action='store_true')
    parser.add_argument('--exclude', type=Path, help='JSON list of topic IDs already used by earlier editions')
    parser.add_argument('--deprioritize', type=Path, help='JSON list of topic IDs whose Reel failed in an earlier edition')
    args = parser.parse_args()
    exclude = read(args.exclude) if args.exclude and args.exclude.is_file() else []
    failed = read(args.deprioritize) if args.deprioritize and args.deprioritize.is_file() else []
    result = prepare(args.date, args.out, args.ledger, exclude, failed)
    if args.recover_short_takes:
        if not args.voice_quota or not args.voice_quota.is_file():
            parser.error('Recovery requires the original persistent voice quota ledger')
        result = revise_short_takes(result, args.out)
    print(json.dumps({'edition': result['edition'], 'new_scripts': {brand: [row['topic_id'] for row in rows]
                      for brand, rows in result['briefs'].items()}, 'research': result['research_counts'],
                      'research_failures': result['research_failures']}, ensure_ascii=False))
    if args.voice_quota:
        voices = narrate(result, args.out / 'voices', args.voice_quota, retry_duration=not args.recover_short_takes)
        print(json.dumps({'verified_free_project': voices['free_project_confirmation'], 'takes': voices['takes']},
                         ensure_ascii=False))
        recorded = {row['id'] for row in voices['takes'] if row['status'] == 'recorded'}
        # Two recorded narrations (a spare may stand in for a primary) are enough for a brand's day.
        voiced = sorted(brand for brand, rows in result['briefs'].items()
                        if sum(row['topic_id'] in recorded for row in rows) >= 2)
        json_write(args.out / 'voices' / 'VOICED.json', {'edition': result['edition'], 'brands': voiced,
                                              'missing': sorted(set(result['briefs']) - set(voiced)),
                                              'recorded': sorted(recorded)})
        print(json.dumps({'voiced_brands': voiced}, ensure_ascii=False))
        # One brand with both narrations is enough to produce that brand's day; the other is reported.
        if not voiced:
            raise SystemExit(1)
