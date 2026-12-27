"""Reviewed editorial notes for sources whose operational material is withheld."""
import json
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

ROOT = Path(__file__).resolve().parents[1]
NOTES = json.loads((ROOT / 'config/editorial-withheld.json').read_text())
ALIASES = {'a6468e19f82c': '94ceb01449d4', '5668364a46fe': '23d86ed438ed', '79f3323638fa': '23d86ed438ed'}
ALIASES['5884ed328a55'] = 'ff76765b0f82'
WITHHELD = set(NOTES) | set(ALIASES)
# Otherwise safe articles can syndicate restricted material in their page bodies.
EXCLUDED_RECEIPTS = {'23cdaead3796', '5eb2de5b9732', '7090b3ccd4b6', 'b0688f10e7bd', 'c7c179b0eeff', 'fea53b8e6fc8'}
EXCLUDED_RECEIPTS |= {'4956588fb6d5', '87fd2c490c42'}
EXCLUDED_RECEIPTS.add('23db2658be57')
WITHHELD_RECEIPT_TITLES = {'324db235ef76': 'Security research receipt withheld',
                           'e73540257044': 'AI access policy receipt withheld'}
WITHHELD_RECEIPT_TITLES.update({'1e24eae9cfa2': 'Security model duplicate receipt withheld', 'ca66f82ea34e': 'Security research receipt withheld', '37c399f983d3': 'Security research receipt withheld', '2b3b8be0e233': 'Security research duplicate receipt withheld', '666ee8e0983b': 'Security incident receipt withheld'})
WITHHELD_RECEIPT_TITLES['d15829e166be'] = 'Security research duplicate receipt withheld'
WITHHELD_RECEIPT_TITLES.update({'af49c0770ff8': 'Biotechnology reporting receipt withheld', '8e83f5d6bdba': 'Export-control reporting receipt withheld', '5f7bdf130fde': 'Distribution service receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'9887089dc47a': 'Security research duplicate receipt withheld', '65f8faeff2e8': 'Security incident reporting receipt withheld', '8ca754629280': 'Cryptography research receipt withheld', 'bffa0f3d7b3a': 'Safeguard discussion receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'438589aa4aab': 'Biotechnology research receipt withheld', 'b5d5b7985de8': 'Biotechnology reporting receipt withheld', '8a26d2ec3c57': 'Agent configuration receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'7018e48f06a0': 'Safeguard discussion receipt withheld', '3cbb92ca3d6c': 'Privacy and security reporting receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'0c638f65cd4a': 'Security tooling receipt withheld', '878d3c056c2f': 'Biotechnology research roundup receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'675eb0ae7f69': 'Military reporting receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'1b603e2979d7': 'Security incident receipt withheld', '34c36489fa90': 'Uncorroborated product timeline receipt withheld', '60ebf1089da3': 'Prelaunch speculation receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'6a94993bc08c': 'Parser security research receipt withheld', '9bb9bbd7474e': 'Unconfirmed financing receipt withheld', 'e86782448f3d': 'Child safety reporting receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'9c02863da2a0': 'Unverified aviation reporting receipt withheld', '5c9ce696a367': 'Unverified policy reporting receipt withheld', '38705c575922': 'Unverified security reporting receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'b115428dc5b0': 'Repeated security incident receipt withheld', 'cc418de17f40': 'Security incident reporting receipt withheld', '7616bfb3052c': 'Unverified financial reporting receipt withheld', '02268d96fff7': 'Unverified investing research receipt withheld', '1b2429fcea93': 'Unverified AI policy discussion receipt withheld', 'd434197aca90': 'Overlapping technical roundup receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'27033edfe89a': 'Unverified opinion receipt withheld', 'a586e79b2d51': 'Unverified allegation receipt withheld', 'c0e5f6fcffa2': 'Overlapping safeguards discussion receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'7b463a4b8c12': 'Sensitive research discussion receipt withheld', '3cf91342186a': 'Unverified campaign receipt withheld', '795af80142ec': 'Unverified investing research receipt withheld', 'b6af86bf4215': 'Unsupported pricing commentary receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'87875c835b3a': 'Specialized mathematics receipt withheld', 'e196a65611bd': 'Military reporting receipt withheld', '778faa298e2a': 'Repeated security incident receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'bd2bbe484d81': 'Biotechnology reporting receipt withheld', '8405c2b53d0e': 'Biotechnology reporting receipt withheld', '22f654fde0b5': 'Unverified infrastructure reporting receipt withheld', 'be6c2e111ac0': 'Unverified financing receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'14bd4cb8251d': 'Privacy incident receipt withheld', 'e2f0af448764': 'Cybersecurity analysis receipt withheld', 'be80b39c833d': 'Cybersecurity tooling receipt withheld', '419a3907ecc8': 'Internal model safety incident receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'5d151156fa7f': 'Internal model safety incident receipt withheld', '84b8da462a55': 'Internal model safety incident receipt withheld', 'd14a9e90d4af': 'Internal model safety incident receipt withheld', 'e3c0d6558c3c': 'Internal model safety incident receipt withheld', '9a1c8a091110': 'Internal model safety incident receipt withheld', 'ca43939e7cd4': 'Cybersecurity analysis receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'2c453873db05': 'Specialized mathematics receipt withheld', '91a5926504c1': 'Scientific research receipt withheld', 'ee892b0169a3': 'Agent configuration receipt withheld', '80379a680400': 'Sensitive technical commentary receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'968451447739': 'Sensitive data collection receipt withheld', 'e08e5614c5e6': 'Security vulnerability receipt withheld', '887a54d7e682': 'Offensive cyber capability receipt withheld', 'bcd5b39300b9': 'Sensitive model safeguards receipt withheld', 'b347120746e7': 'Data retrieval tooling receipt withheld', '4a76e02e90cf': 'Model safeguards discussion receipt withheld', '6398e4867565': 'Specialized cryptography statement receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'6231aa495a38': 'Model safeguards discussion receipt withheld', '2318a69ec3ed': 'Safeguard evasion tooling receipt withheld', 'c7a84f8d9dd6': 'Offensive cyber capability receipt withheld', 'e3dd83f75153': 'Unverified personal allegations receipt withheld', '23dacac165f4': 'Unverified technical reporting receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'273559ab15a0': 'Security testing receipt withheld', '77f5fdf3ada6': 'Sensitive technical research receipt withheld', '0abb56efd039': 'Sensitive research report receipt withheld', '226bf4d5025c': 'Cyber incident reporting receipt withheld', 'e615c0a85345': 'Specialized security research receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'5087dba26c90': 'Sensitive technical research receipt withheld', '542bfa52e470': 'Unverified cybersecurity policy receipt withheld', '4e981e6e9fab': 'Unverified technical claims receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'be7bed23180c': 'Specialized cryptography receipt withheld', '5a49f33eb03b': 'Safeguard evasion tooling receipt withheld', 'a3d73d5a6575': 'Model threat evaluation receipt withheld', 'e64956dd9171': 'Model threat evaluation reporting receipt withheld', 'de4cb47687ef': 'Software security fix receipt withheld', '9f8d87eacbbe': 'Sensitive usage discussion receipt withheld', '6a01c37a587a': 'Repeated technical research receipt withheld', 'b72168d17045': 'Unreviewed technical material receipt withheld', 'ea5c8a292537': 'Unreviewed safety discussion receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'eea346f67386': 'Unreviewed agent tooling receipt withheld', '7f7c74943f5e': 'Specialized cryptography reporting receipt withheld', 'af3e7390007d': 'Export-control reporting receipt withheld', 'd869ae29718e': 'Cyber incident reporting receipt withheld', '8e5f9c297340': 'Cybersecurity research receipt withheld', 'da3b286fd2cc': 'Security scanning research receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'9d1035f4d4b9': 'Model threat evaluation receipt withheld', '9ce645c3e0eb': 'Security vulnerability receipt withheld', 'f2b38c03d7b6': 'Military reporting receipt withheld', '0146d621a37c': 'Sensitive misuse reporting receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'62c9990327d3': 'Specialized cryptography receipt withheld', '3ae40f6fe8fa': 'Cyber threat research receipt withheld', 'c81d9369b294': 'Agent security research receipt withheld', '6206eae9fcf4': 'Unreviewed technical research receipt withheld', 'c81b9c1db7f3': 'Security scanning research receipt withheld', '165ec0e69c7a': 'Model threat evaluation receipt withheld', 'ba3f63c6a46f': 'Model threat evaluation reporting receipt withheld', '7a551598ace2': 'Unverified cryptography reporting receipt withheld', '6fd64036c49f': 'Unverified model training receipt withheld', 'ec7f9aaa9e15': 'Unverified internal model use receipt withheld', 'ae2df695457c': 'Unverified product discussion receipt withheld', 'b108d2f5f313': 'Unreviewed sensitive research receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'9f1df7ebf2e2': 'Unreviewed security engineering receipt withheld', '33e4bb5227aa': 'Unverified internal model use receipt withheld', 'cec00feda4f2': 'Unverified security discussion receipt withheld', '8cab197dc9c1': 'Model threat evaluation receipt withheld', 'decc1952a3e8': 'Cyber threat reporting receipt withheld', 'c1ae31be19ff': 'Cybersecurity tooling reporting receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'ff015975649b': 'Unreviewed agent research receipt withheld', '04abcc122b6d': 'Model threat evaluation reporting receipt withheld', '74ebc7023dde': 'Unverified product restriction receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'95313a0a82a6': 'Unverified biology research receipt withheld', '18f790353dd5': 'Agent oversight reporting receipt withheld', 'b0ffead9295e': 'Offensive cyber research receipt withheld', '7e2bd452f3d1': 'Model threat evaluation reporting receipt withheld', 'e1c15ae1c5d3': 'Specialized cryptography receipt withheld', 'afd5ca4c9b41': 'Unverified product restriction receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'ca37bb087e22': 'Unverified product restriction receipt withheld', '929ab26bae97': 'Cryptanalysis reporting receipt withheld', 'd724cb5a8948': 'Sensitive personal account receipt withheld', 'e50cd849cbf9': 'Unreviewed model risk receipt withheld', 'ea10a1f18c64': 'Model threat evaluation receipt withheld', 'ade973bdce40': 'Unreviewed model capability receipt withheld', '6d608259f8e9': 'Unreviewed experimental research receipt withheld', '61286b14a33b': 'Model threat evaluation reporting receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'91d8d9e1e7cb': 'Unreviewed technical guide receipt withheld', '798c7dfb61cd': 'Unverified product restriction receipt withheld', '0afa5131917a': 'Private account dispute receipt withheld', '0c273f288413': 'Unreviewed cyber discussion receipt withheld', '6abcb46d3027': 'Offensive cyber research receipt withheld', '576599bd8991': 'Unreviewed military reporting receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'1e5ccc1be003': 'Military reporting receipt withheld', 'e20212ddd5e7': 'Unreviewed cyber incident receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'e6d203a42be3': 'Unreviewed sensitive technical receipt withheld', 'bc00039a092e': 'Unreviewed sensitive technical receipt withheld', '52ae3cf5c64a': 'Unreviewed sensitive technical receipt withheld', 'fecd73b54b1c': 'Unreviewed sensitive technical receipt withheld', 'eeaa61952f84': 'Unreviewed sensitive technical receipt withheld', '721b666bfe1d': 'Unreviewed sensitive technical receipt withheld', 'd851a2adf981': 'Unreviewed sensitive technical receipt withheld', '50cd6c449406': 'Unreviewed sensitive technical receipt withheld', '33eb1cf35cf2': 'Unreviewed sensitive technical receipt withheld', 'e570a919fc17': 'Unreviewed sensitive technical receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'34469507068c': 'Unreviewed sensitive receipt withheld', '4a5d6b91e5c5': 'Unreviewed sensitive receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({'b9a0b0b8aa66': 'Unreviewed single-source political and military receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({})
WITHHELD_RECEIPT_TITLES.update({'0c497059c2c0': 'Unverified or offensive single-source receipt withheld', '8be639da12c3': 'Unverified or offensive single-source receipt withheld'})
WITHHELD_RECEIPT_TITLES.update({})
WITHHELD_RECEIPT_TITLES.update({'02ed8decff87': 'Opinion or tabloid receipt with personal allegations withheld', '6898393f3f9f': 'Opinion or tabloid receipt with personal allegations withheld'})
EXCLUDED_RECEIPTS.update(WITHHELD_RECEIPT_TITLES)
CACHE_WITHHELD = WITHHELD | EXCLUDED_RECEIPTS | {'489008422033', 'b0c31fca6029'}


def sanitize_feed_urls(row):
    for field in ('url', 'newsletter_url', 'feed_url'):
        value = row.get(field) or ''
        if not any(key in value.lower() for key in ('accesstoken=', 'gift=', 'sharetype=')):
            continue
        parts = urlsplit(value)
        params = parse_qsl(parts.query, keep_blank_values=True)
        scrub = {'accesstoken'}
        if parts.hostname in {'www.theatlantic.com','theatlantic.com'}: scrub.add('gift')
        if parts.hostname in {'www.ft.com', 'ft.com'} and any(k.lower() == 'sharetype' and v.lower() == 'gift' for k, v in params):
            scrub.update({'sharetype', 'token'})
        query = [(k, v) for k, v in params if k.lower() not in scrub]
        row = {**row, field: urlunsplit(parts._replace(query=urlencode(query)))}
    return row


def safe_receipt(row):
    """Keep receipt/date membership, not the restricted excerpt or its locator."""
    sid = row.get('id')
    if sid in WITHHELD_RECEIPT_TITLES:
        return {**{k: row[k] for k in ('id', 'source', 'score', 'comments', 'ai_matches') if k in row},
                'title': WITHHELD_RECEIPT_TITLES[sid], 'url': '', 'summary': ''}
    if sid in EXCLUDED_RECEIPTS:
        return {**row, 'url': '', 'summary': ''}
    if sid not in WITHHELD:
        return row
    return {**{k: row[k] for k in ('id', 'source', 'score', 'comments', 'ai_matches') if k in row},
            'title': NOTES[ALIASES.get(sid, sid)][0], 'url': '', 'summary': ''}


def render_reviewed_spanish():
    """Generate the reviewed ES counterparts without falling back to old translations."""
    from i18n import stamp
    headings = {'## Summary': '## Resumen', '## Source': '## Fuente',
                '## Related pages': '## Páginas relacionadas',
                'Source link withheld by editorial policy.': 'Enlace original omitido por criterio editorial.',
                '_No related entity or concept page yet._': '_Aún no hay páginas relacionadas._'}
    for sid, (title, es_title, prose, es_prose) in NOTES.items():
        en = ROOT / 'wiki' / 'summaries' / (sid + '.md')
        es = ROOT / 'wiki_es' / 'summaries' / en.name
        lines = en.read_text().splitlines()
        lines[0] = '# ' + es_title
        lines[lines.index(prose)] = es_prose
        es.write_text('\n'.join(headings.get(line, line) for line in lines) + '\n')
        stamp(en)
