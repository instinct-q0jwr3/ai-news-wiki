#!/usr/bin/env python3
"""Regenerate story summaries and contextual, cross-linked wiki pages."""
from __future__ import annotations
import datetime as dt, json, re
from collections import Counter, defaultdict
from pathlib import Path
from editorial_render import complete_excerpt, group_sources
from editorial_safety import ALIASES, CACHE_WITHHELD, NOTES, WITHHELD, render_reviewed_spanish, safe_receipt

ROOT=Path(__file__).resolve().parents[1]; WIKI=ROOT/'wiki'; RAW=ROOT/'raw'/'snapshots'
# Keep these feed receipts in snapshots without promoting them into editorial pages.
EDITORIAL_EXCLUSIONS={'02e767b28669', '1b53cfc18de1', 'ee1acb43a406', 'c7c179b0eeff', 'd9f9a014544b', '61c873735de6', 'abf02e5c20c1', '8926862d0ac0', '817acb9b4c66', '34760e5b0bd0', '9e3da324d10d', '6209b925fc59', '139f786f17bd', 'a32eb64fe450', '1c9b7330e3f5', 'ddf3853723dc', '91ba11f9b7ae'}
# Skip a covered launch recap and leads with unsupported claims or no verifiable article URL.
EDITORIAL_EXCLUSIONS |= {'787a9bf56bbb', '913d7344ecd9', '8317905b1547', '02bcf4d8b3fd'}

# December 15 evening: duplicate coverage, unverified claims, and material outside editorial scope.
EDITORIAL_EXCLUSIONS |= {
    '16cac14b258c', '2199387b7f0d', '23cdaead3796', '2ffd5eed8363', '4f9614c39115', '5eb2de5b9732',
    '7090b3ccd4b6', '7ec2f8525b8b', '8931caa4e5c8', '94f85c7e24a6', '9701fb7aa336', '9d2ff7fe1b8d',
    '9eb7efce7e7d', 'a5606776de6a', 'afda3f0fb4ad', 'b0688f10e7bd', 'b2deba930a97', 'bf6c2eb5e68d',
    'cd79fe315d85', 'd4eb37dada6f', 'fd9af6d4dd67', 'fea53b8e6fc8',
}

# Midnight: preserve duplicate, out-of-scope and unverified receipts without promoting them.
EDITORIAL_EXCLUSIONS |= {
    '085022766526', '3106b7690e4a', '4956588fb6d5', '62acabd792dc', '802ea38400b4', '87fd2c490c42',
    '97f6068cf373', '993715c8e959', 'ab4a17639c2c', 'b4deca95f4eb', 'da8f9c8e33b2', 'dab105ed2994',
    'e53f7568b68f',
}

# Morning pass: duplicate coverage, a publisher homepage and military procurement detail.
EDITORIAL_EXCLUSIONS |= {'b979e93f22c4', '4f2e979d18f7', '23db2658be57'}
EDITORIAL_EXCLUSIONS |= {'324db235ef76', 'e73540257044', 'bf3b25d23b59'}
EDITORIAL_EXCLUSIONS |= {'1e24eae9cfa2', '1e9c9f5ea61d', '27887e081dac', '2b3b8be0e233', '37c399f983d3', '3a5255398a31', '4c1fe166cc71', '5362b7a3f931', '5fb55874f15e', '666ee8e0983b', 'acb85fbbcaec', 'ca66f82ea34e', 'd4811dabb8ac'}

EDITORIAL_EXCLUSIONS.update(['4aae67bcab8c', '523f43266f94', 'a100e52634c4', 'a87310dd8787', 'ae429b10174b', 'd15829e166be', 'd5babc81695a', 'd6830922a6fa'])

# A generic social profile did not substantiate this separate ranking receipt.
EDITORIAL_EXCLUSIONS.add('1ffab999331a')

EDITORIAL_EXCLUSIONS.update(['0aa4344eb290', '282b5c0a8949', '28f171787bc0', '44cd607a9692', '5f7bdf130fde', '7f57b5c7aaad', '8e83f5d6bdba', 'a5b26dd91c4c', 'af49c0770ff8', 'd0f375342b85'])

EDITORIAL_EXCLUSIONS.update(['0ccfb22b73f6', '65f8faeff2e8', '6a8c9b33de45', '8ca754629280', '9887089dc47a', 'bffa0f3d7b3a', 'f57815467662'])

EDITORIAL_EXCLUSIONS.update(['06d6751fda5d', '2f146d3ace28', '438589aa4aab', '58b6dc322466', '662008bec1ad', '68d6b64b4f02', '6b3959f777eb', '740287cf0a83', '8a26d2ec3c57', '96e91051257b', '9f6782949f3e', 'b5d5b7985de8', 'd0bce6f9f860', 'e91de08f35fd', 'ec5009165fb0'])

EDITORIAL_EXCLUSIONS.update(['048acdf4ab57', '12212194f42f', '3cbb92ca3d6c', '51038f83d6e9', '7018e48f06a0', '723f8ab523df', '7ddc2d313ee1', '841c8b0cd1dc', '8dd1bd0aeb73', 'b0c7db86da83', 'bf4acebf796a'])

EDITORIAL_EXCLUSIONS.update(['0c638f65cd4a', '3a21efd99e7d', '878d3c056c2f', 'fdcd7e566ab5'])

EDITORIAL_EXCLUSIONS.update(['0af5015da759', '1e48cfdc8bc0', '675eb0ae7f69', '70f9c63ca94a', 'a1ebb7bcd21d', 'a4366249591c'])

EDITORIAL_EXCLUSIONS.update(['15c3b680fdcc', '1b603e2979d7', '1b86ba63eeff', '34c36489fa90', '352984ca89dc', '491ebde6599b', '531d3ccbc995', '558c35f59917', '5ffa31394214', '60ebf1089da3', '6aa68924a73a', '6b462a07c660', '8a524ccbf436', '9392c07e9aba', '986e5a9457e9', '9be3496d6b99', '9f50e29b1f1f', 'b8d5d3ff71a2', 'f9ac3af50d28'])

EDITORIAL_EXCLUSIONS.update(['097209afcd8c', '4514f716f029', '6a94993bc08c', '6b407201ea68', '7296f5465e8b', '8626f433d499', '8eb9b664ecf6', '9b9b4bbeac99', '9bb9bbd7474e', '9ca48d8cc3ec', '9ef4eecc6027', 'd5a132b33ad3', 'dd09ae986b47', 'e86782448f3d', 'ec363d2abaed', 'ef8a9facd917'])

EDITORIAL_EXCLUSIONS.update(['b7cca4371767', 'fe451ad0a1c8'])

EDITORIAL_EXCLUSIONS.update(['1e7329d37d14', '38705c575922', '5c9ce696a367', '7419ea60d71e', '96a4705b751a', '9c02863da2a0', 'df9f1054aec3', 'f203282df4ab', 'f985029350f1'])

EDITORIAL_EXCLUSIONS.update(['02268d96fff7', '1b2429fcea93', '7616bfb3052c', 'b115428dc5b0', 'cc418de17f40', 'd434197aca90', 'f09847564411'])

EDITORIAL_EXCLUSIONS.update(['13efe6388c47', '27033edfe89a', '9c9f4885e644', 'a586e79b2d51', 'c0e5f6fcffa2', 'fc6ccfc1f6bf'])

EDITORIAL_EXCLUSIONS.update(['05714f6b6d0b', '2cd7c6e4eaf0', '32903f6fc5ce', '3cf91342186a', '795af80142ec', '7b463a4b8c12', 'b6af86bf4215', 'b6c58b2d055c'])

EDITORIAL_EXCLUSIONS.update(['05d2ba748ae7', '778faa298e2a', '87875c835b3a', 'db85fff35101', 'e196a65611bd'])

EDITORIAL_EXCLUSIONS.update(['1c3659e59172', '22f654fde0b5', '75c5ac032bb7', '8405c2b53d0e', '9126ec1cb6e8', 'bd2bbe484d81', 'be6c2e111ac0', 'dbd8a00beb5a'])

EDITORIAL_EXCLUSIONS.update(['575c7068ff96', '702e638e5bf9', 'c7ada3866d85', 'ce3b22485e4d', 'f14d77d60b5d'])

EDITORIAL_EXCLUSIONS.update(['0d796dfd0e56', '14bd4cb8251d', '35bf58d2327f', '419a3907ecc8', '6037d3a3b248', '76d0bb054c87', '7da58fddb380', '9c6ffa3c9b69', 'be80b39c833d', 'cc473bf7eb1a', 'de7df31807b1', 'e1e88fac4dd6', 'e2f0af448764', 'eec1baf1506b'])

EDITORIAL_EXCLUSIONS.update(['0abe742b5e53', '10b6fe171797', '5d151156fa7f', '84b8da462a55', '9a1c8a091110', 'c09b08e21add', 'c8f3b8d56d5b', 'ca43939e7cd4', 'd14a9e90d4af', 'dc2e36b4639c', 'e3c0d6558c3c'])

EDITORIAL_EXCLUSIONS.update(['15d8de08b906', '21059f4ae056', '5a1309698d51', '6e2bb0dad3fd', '853b88d778f3', '92afc4c73b46', 'a65a7e0ed44b', 'bdaf98c3794d'])

EDITORIAL_EXCLUSIONS.update(['1982fa9abe4f', '22e0e3e278bd', '2b294b84a259', '2c453873db05', '3d40ac3cde18', '3f4c32b27323', '4e2d6950d343', '80379a680400', '874fbc6af041', '88a529117ded', '91a5926504c1', '91c086e9e3d8', 'ad415b2bc3fc', 'b308987053b0', 'c25f584baaae', 'c333b7071a24', 'd04c0a0ca23d', 'd2a7d86e5de1', 'ea6bee68d74f', 'ebf91b63d1d9', 'ee892b0169a3', 'f332616f4290', 'f544191f3d8f'])

EDITORIAL_EXCLUSIONS.update(['1f947ed65eb8', '3015c8b7cea4', '3a55d0aca85f', '4a76e02e90cf', '4fad9ad24d54', '61fb7ed4a703', '6398e4867565', '826a792c1865', '887a54d7e682', '89535d31af65', '968451447739', 'a87636cf137f', 'b347120746e7', 'b51e7cccab92', 'bcd5b39300b9', 'ccd572064cc2', 'd15e189af07c', 'd662ec6769cb', 'e08e5614c5e6', 'e9e81a096947', 'eeef03250e71', 'fb2fe61f6ab6', 'fd2584e3c99a'])

EDITORIAL_EXCLUSIONS.update(['2318a69ec3ed', '23dacac165f4', '6231aa495a38', '72282c3d1a54', '8f09174f6613', '91016f88910a', '95b30359f55f', 'b1640d87ccb8', 'b2e5570b6f04', 'c7a84f8d9dd6', 'd774c51e866f', 'db7d592298b6', 'e3dd83f75153', 'e9452b104d5c'])

EDITORIAL_EXCLUSIONS.update(['0abb56efd039', '11d425c93bd9', '226bf4d5025c', '22d39a52cd32', '273559ab15a0', '3c2b80aca618', '469229f8ebde', '586aa2a6ffd2', '714a80142277', '77f5fdf3ada6', '7ce285a9300a', '81bf62627005', 'a47b2126b0b6', 'a4ab116bc9fb', 'c29ba41e24e6', 'e615c0a85345', 'f73ad90e1d41', 'f906b4776aa0', 'fe106ab76662'])

EDITORIAL_EXCLUSIONS.update(['07fd51303323', '2c4fed5fbf89', '308bb00f5ce0', '314f369eaaac', '3b57f82c45be', '4342f28d058c', '4706ff1c5ead', '4e981e6e9fab', '5087dba26c90', '542bfa52e470', '5f86a9dc4bfe', '7fc91f27b5ea', '8085764152f1', '87351c4a9503', '8f2564af9c55', '9d8f6736f316', 'cf81cfd946f0', 'e288e93c1515', 'eade8a123072', 'f36ee8f242c3', 'fa77e4c1f7fb'])

EDITORIAL_EXCLUSIONS.update(['457267244614', '5a49f33eb03b', '5d84907eee40', '6a01c37a587a', '9f8d87eacbbe', 'a3d73d5a6575', 'a9b3e4fb3d69', 'b3846079969a', 'b72168d17045', 'bb8653672cde', 'bc9db8e3bec1', 'be7bed23180c', 'beb778465fd4', 'de4cb47687ef', 'e64956dd9171', 'ea2f24a571d8', 'ea5c8a292537', 'f1b6ab423d65'])

# This alternate receipt already redirects to the reviewed canonical story.
EDITORIAL_EXCLUSIONS.add('9b9df912be57')

EDITORIAL_EXCLUSIONS.update(['3ccf6dde584e', '7f7c74943f5e', '8e5f9c297340', 'af3e7390007d', 'd2ca81f510dc', 'd5c95e43c539', 'd869ae29718e', 'da3b286fd2cc', 'eea346f67386'])

EDITORIAL_EXCLUSIONS.update(['0146d621a37c', '0f16bd921bc2', '3b7bd2dacc88', '41d669d25f3f', '4dfd5eeb333f', '56b5f639e55c', '56b664af441b', '9ce645c3e0eb', '9d1035f4d4b9', '9fb285bb217c', 'dce4c6fdc756', 'e543193f818e', 'ec032796b8db', 'f2b38c03d7b6'])

EDITORIAL_EXCLUSIONS.update(['165ec0e69c7a', '3402fdae706c', '364b5a1ea400', '3ae40f6fe8fa', '42f7718f07bf', '4532ceca021c', '5095967635f1', '6206eae9fcf4', '62c9990327d3', '6fd64036c49f', '7565d0270547', '76fa61ac7f94', '7a551598ace2', '993fd8e66a87', 'a58c9dc89c79', 'a814790bf029', 'ad98dbbf191d', 'ae2df695457c', 'ae6313478508', 'b108d2f5f313', 'b2fa2273d29f', 'ba3f63c6a46f', 'bd3aca396fcf', 'c0663dafa143', 'c26b02bd6afa', 'c3905c3a6bf1', 'c81b9c1db7f3', 'c81d9369b294', 'd844262a7d80', 'ec7f9aaa9e15'])

EDITORIAL_EXCLUSIONS.update(['01bf5fb8ed00', '07da773b3e7a', '33e4bb5227aa', '4e8a190a62b2', '6b8c5be75f6a', '757f8cbaf0a8', '84817cebbd6b', '8cab197dc9c1', '9f1df7ebf2e2', 'a174ef8fc85e', 'ada31fa159f1', 'c05d01076be9', 'c1ae31be19ff', 'cec00feda4f2', 'decc1952a3e8'])

EDITORIAL_EXCLUSIONS.update(['04abcc122b6d', '2102e2e56140', '4c3645e3b7c6', '74ebc7023dde', 'ff015975649b'])

EDITORIAL_EXCLUSIONS.update(['18f790353dd5', '6d610930f494', '7c1bb3ef8506', '7e2bd452f3d1', '95313a0a82a6', 'add707648567', 'afd5ca4c9b41', 'b0ffead9295e', 'bb87540d07e9', 'cb235ff822e5', 'cc5d8ed353dc', 'e1c15ae1c5d3'])

EDITORIAL_EXCLUSIONS.update(['2a3e411aa985', '58e0863c7957', '61286b14a33b', '6d608259f8e9', '7ee46b277d8e', '83457fa07b32', '929ab26bae97', 'a25e084bcef8', 'ade973bdce40', 'bf672f460f05', 'ca37bb087e22', 'd39c216a144f', 'd724cb5a8948', 'e50cd849cbf9', 'ea10a1f18c64', 'f3e0182fe9e2'])

EDITORIAL_EXCLUSIONS.update(['0afa5131917a', '0c273f288413', '2ea3f1c2f824', '576599bd8991', '6abcb46d3027', '74452d30f9e5', '78b487843719', '798c7dfb61cd', '91d8d9e1e7cb', 'e50008d52348'])

EDITORIAL_EXCLUSIONS.add('ad7c8fd6dea5')

EDITORIAL_EXCLUSIONS.update(['1e5ccc1be003', '3da2d00929e2', 'c2cdcca05c85', 'e20212ddd5e7'])

EDITORIAL_EXCLUSIONS.update(['05b02e357189', '08ea23f2adb2', '10026db90b31', '1dad5f38fc3d', '33eb1cf35cf2', '429bc4994bde', '476513704656', '50cd6c449406', '52ae3cf5c64a', '721b666bfe1d', '75f4f704a34e', '893214539506', '8b25426eeaab', 'bc00039a092e', 'c0abbd9098a1', 'c42588ec1ef4', 'cd00f41ba064', 'd28e46e0e0e5', 'd851a2adf981', 'e570a919fc17', 'e6d203a42be3', 'e7035195126e', 'eeaa61952f84', 'f75307ca95a3', 'fecd73b54b1c'])

EDITORIAL_EXCLUSIONS.update(['188a75a13248', '33125a0511fb', '34469507068c', '4a5d6b91e5c5', '52b8c268d228', '58814d624d3b', '7c204f0b164f', 'fc8ccd731cfd'])

EDITORIAL_EXCLUSIONS.update(['155fc5eb18c5', 'b9a0b0b8aa66'])

EDITORIAL_EXCLUSIONS.update([])

EDITORIAL_EXCLUSIONS.update(['0901173861db', '0c497059c2c0', '119f360c76d3', '8be639da12c3', '98faad97ae09', '9f5fbee5ad6d', 'cf30c2969cf2'])

EDITORIAL_EXCLUSIONS.update(['2d222a25a775', '2d25f1b13299', '42d9ddb9348a', '869470ac98a8', 'b7158a3d53c4'])

EDITORIAL_EXCLUSIONS.update(['02ed8decff87', '279214fdd9a8', '6898393f3f9f', 'dd96bf52e96f'])

EDITORIAL_EXCLUSIONS.update(['3ca68cd7a5f3', '82f4236bfff2', 'c1420dd8fbe6', 'f5b98cc053c7'])

EDITORIAL_EXCLUSIONS.update(['0d7cadaf3e58', '8ac0ee9dc95e', 'b4a996f8f1c6', 'ba7edf996369', 'f4e5c25a91a0'])

EDITORIAL_EXCLUSIONS.update(['2159b79f5c05', '76395609e2dc', 'aa792282ebde', 'b15de4aebb82'])

EDITORIAL_EXCLUSIONS.update(['16525dc72288', '542f212350db', '57a156d16ff9', '9f6abb9617ae', 'b9f00ce605ed', 'e47940453ca9', 'f21362941b9f'])

EDITORIAL_EXCLUSIONS.update(['03e4c89ecf9b', '35f16729f01e', '3ff098b6c827', 'c620aebc08d0', 'cec33f67a732', 'cf19715aeaf5', 'f50d216b86f4'])

EDITORIAL_EXCLUSIONS.update(['1c4136c4ec72', '2bf8fde9b2a3', '3832bf18f2ae', '4363c04be593', '47cf260959be', '5edbd8f1e0ad', '73e7b698c5f8', '884de02d24c3', '951740b5e96c', '95d24fa2540f', 'a7c61e6ac28d', 'bad1a449d02f', 'bf796629dee5', 'c26e07e3eace', 'c4d774b4a77d', 'd0fb227fab28', 'd4d316126b4e', 'ef54ab087702', 'fd7355d3768e', 'fdbc09525612'])

EDITORIAL_EXCLUSIONS.update(['0a001082af1b', '2a351b633d24', '47e0280c9256', '7809a48f2bab', '809c600c2354', '9428cb816af6', '9724e6755a9f', '982ff602deca', 'b5b91bd382d4', 'da53a76a2bd4'])

EDITORIAL_EXCLUSIONS.update(['1d0189ff8978', '2814506e3acf', '5aca36221e78', 'b3bfc4adc54a', 'c7223a49e0a0'])

ENTITY_DEFS={
 'openai':('OpenAI','organization',['openai','chatgpt','gpt-','codex','sora'],'OpenAI develops frontier AI models and products, including the GPT, ChatGPT and Codex families. This page follows its model releases, agent products, partnerships, business moves, evaluations and safety record.'),
 'anthropic':('Anthropic','organization',['anthropic','claude'],'Anthropic develops the Claude model family and related coding and agent products. This page tracks its research, releases, enterprise strategy, evaluations and safety work.'),
 'google':('Google','organization',['google','gemini','deepmind'],'Google builds AI across Google DeepMind, Gemini and its consumer and cloud products. This page connects model research, product launches, infrastructure and policy developments.'),
 'microsoft':('Microsoft','organization',['microsoft','copilot','azure'],'Microsoft develops and distributes AI through Azure, Copilot, research and major model partnerships. This page follows product, infrastructure, investment and governance developments.'),
 'meta':('Meta','organization',['meta','llama'],'Meta develops open-weight Llama models and deploys AI across its social products. This page follows releases, infrastructure, research, business strategy and governance.'),
 'apple':('Apple','organization',['apple','siri'],'Apple integrates AI into devices and services, with an emphasis on on-device processing and privacy. This page follows model work, product changes, partnerships and deployment constraints.'),
 'alibaba':('Alibaba','organization',['alibaba','qwen'],'Alibaba develops the Qwen model family and AI cloud services. This page follows model releases, agent capabilities, open-weight strategy and commercial deployment.'),
 'hugging-face':('Hugging Face','organization',['hugging face','huggingface'],'Hugging Face operates a major platform for models, datasets and open AI tooling. This page follows releases, research, community infrastructure and open-source policy.'),
}
CONCEPTS={
 'agentic-systems':('Agentic systems',['agent','agentic','tool call','computer use','claude code','agents.md'],'Systems that plan or act through tools. This page tracks architecture, control, observability and adoption.'),
 'external-evaluation':('External AI evaluation',['evaluat','metr','redwood','apollo','aef-1','benchmark'],'Methods used by third parties, standards groups and labs to measure model capability, reliability and risk.'),
 'small-specialist-models':('Small and specialist models',['small model','local-llm','local llm','needle','system one','cua-s1','edge','on-device'],'Narrow or compact models trade breadth for lower cost, latency, privacy or local control.'),
 'ai-safety-incidents':('AI safety incidents and controls',['safety','security','hack','misalign','kill-switch','hallucin','collusion','guardrail'],'A connected record of reported failures, attacks and control proposals. A reported incident does not by itself establish a general risk.'),
}
COMPARISONS={
 'openai-vs-anthropic':('OpenAI vs Anthropic',['openai','gpt-','chatgpt','codex'],['anthropic','claude'],'A running comparison of launches, pricing, business, evaluation and safety. It preserves evidence from both sides rather than declaring a winner.'),
 'generalist-vs-specialist-models':('Generalist vs specialist models',['gpt','claude','gemini','foundation model'],['needle','cua-s1','small model','specialist','local-llm'],'Generalist models maximize breadth and reasoning; specialists optimize cost, latency or a narrow and verifiable action surface.'),
 'open-agents-vs-closed-platforms':('Open agents vs closed platforms',['open source','github','local','agents.md'],['openai','anthropic','salesforce','meta'],'This comparison connects the control and auditability of open agents with the integration and capability of hosted platforms.'),
}


def _load_overlay(name):
    f=ROOT/'raw'/'llm'/name
    if f.exists():
        try: return json.loads(f.read_text())
        except Exception: return {}
    return {}

# Curated overlays (LLM-authored each pass): raw/llm/entities.json, concepts.json, hubs.json.
# Hardcoded definitions win on slug conflicts.
for _slug,_d in _load_overlay('entities.json').items():
    if _slug not in ENTITY_DEFS:
        ENTITY_DEFS[_slug]=(_d['name'],_d.get('kind','organization'),_d['terms'],_d['overview'])
for _slug,_d in _load_overlay('concepts.json').items():
    if _slug not in CONCEPTS:
        CONCEPTS[_slug]=(_d['name'],_d['terms'],_d['overview'])

def _slugify(s):
    return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')

def briefing_sections_all():
    """Authored sections across daily AND weekly digests (schema 3):
    [(page_from_concepts_dir, label, title, [concept...])]."""
    out=[]
    for f in sorted((ROOT/'raw'/'llm').glob('digest-*.json')):
        try: d=json.loads(f.read_text())
        except Exception: continue
        day=d.get('date') or f.stem.replace('digest-','')
        for sec in d.get('sections') or []:
            out.append((f'../daily/{day}.md', day, sec.get('title','Section'), sec.get('concepts') or []))
    for f in sorted((ROOT/'raw'/'llm').glob('weekly-*.json')):
        try: d=json.loads(f.read_text())
        except Exception: continue
        slug=d.get('week') or f.stem.replace('weekly-','')
        for sec in d.get('sections') or []:
            out.append((f'../weekly/{slug}.md', f'Week {slug}', sec.get('title','Section'), sec.get('concepts') or []))
    return out

def _concept_slug_name(c):
    if isinstance(c,dict): return c.get('slug',''), c.get('name') or c.get('slug','').replace('-',' ').title()
    return str(c), str(c).replace('-',' ').title()

# Open concepts named by authored briefing sections join CONCEPTS (curated entries win).
for _page,_label,_title,_cs in briefing_sections_all():
    for _c in _cs:
        _slug,_name=_concept_slug_name(_c)
        if _slug and _slug not in CONCEPTS:
            CONCEPTS[_slug]=(_name,[],f'An open concept gathered from briefing sections, first referenced on {_label}. It accrues every daily or weekly section that touches it; curated terms and overview can replace this note.')

def digest_section_refs():
    """concept slug -> [(page, label, section title)] from authored digests, oldest first."""
    refs={}
    for page,label,title,cs in briefing_sections_all():
        for c in cs:
            slug,_=_concept_slug_name(c)
            if slug: refs.setdefault(slug,[]).append((page,label,title))
    return refs

import html as _html, time, urllib.request

CACHE=ROOT/'raw'/'cache'/'sources'
FETCH_BUDGET_S=420; FETCH_DELAY_S=0.8; MAX_FETCHES=150; MAX_TEXT=60000
UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36','Accept':'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8','Accept-Language':'en-US,en;q=0.9'}
PAYWALL_DOMAINS={'wsj.com','ft.com','bloomberg.com','nytimes.com','theinformation.com','science.org','sfchronicle.com','theathletic.com','washingtonpost.com','economist.com','newyorker.com','thetimes.co.uk','latimes.com','hbr.org','foreignaffairs.com','theatlantic.com','technologyreview.com','statnews.com','barrons.com','afr.com','theaustralian.com.au','bizjournals.com','seekingalpha.com'}
WALL_MARKERS=re.compile(r'subscribe to (continue|keep reading|read)|subscription (is )?required|sign in to continue|already a subscriber|this (article|story|content) is for (our )?(subscribers|members)|premium (article|content)|create a free account|to keep reading,? (please )?(sign in|subscribe|register)|unlock this article|behind a paywall|support (our|independent) journalism',re.I)
BOTBLOCK_MARKERS=re.compile(r'cf-chl|just a moment|verify you are a human|checking your browser|are you a robot|attention required|access denied|px-captcha|perimeterx|datadome|request blocked',re.I)
def classify_block(body,http_code=None):
    seg=(body or '')[:60000]
    if WALL_MARKERS.search(seg): return 'paywall'
    if http_code in (401,402,403) or BOTBLOCK_MARKERS.search(seg): return 'bot-block'
    return 'error'
SOURCES={}; RICH={}; NEW_IDS=set(); NEW_STORIES=[]; LATEST_DAY=''; MERGED={}

STOPWORDS=set('a an the and or but if then else when at by for with about into through during before after above below to from up down in out on off over under again further once here there all any both each few more most other some such no nor not only own same so than too very can will just should now is are was were be been being have has had having do does did doing would could ought i you he she it we they them his her its our their this that these those am of as'.split())
JUNK=re.compile(r'cookie|subscribe|sign[ -]?up|newsletter|all rights reserved|advertisement|terms of service|privacy policy|follow us|share this|enable javascript|verify you are|listen to this post|watch on youtube|listen to podcast|views\s+\d+\s+replies|\d+\s+reposts?\b.{0,12}\blikes\b',re.I)

class _RedirectHandler(urllib.request.HTTPRedirectHandler):
    def http_error_308(self,req,fp,code,msg,headers):
        return self.http_error_301(req,fp,301,msg,headers)
_opener=urllib.request.build_opener(_RedirectHandler)

def fetch_url(url):
    req=urllib.request.Request(url,headers=UA)
    try:
        with _opener.open(req,timeout=10) as r:
            ct=r.headers.get('content-type','')
            if 'html' not in ct: return None,f'unsupported content-type: {ct}','error'
            raw=r.read(1500000)
        return raw.decode('utf-8','replace'),None,None
    except urllib.error.HTTPError as e:
        try: seg=e.read(60000).decode('utf-8','replace')
        except Exception: seg=''
        return None,f'HTTP {e.code}',classify_block(seg,e.code)
    except Exception as e:
        return None,str(e)[:160],'error'

def html_to_text(h):
    h=re.sub(r'(?is)<(script|style|noscript|svg|form|nav|footer|header|aside|iframe)[^>]*>.*?</\1>',' ',h)
    m=re.search(r'(?is)<article[^>]*>(.*?)</article>',h)
    seg=m.group(1) if m else h
    ps=re.findall(r'(?is)<p[^>]*>(.*?)</p>',seg)
    bq=re.findall(r'(?is)<blockquote[^>]*>(.*?)</blockquote>',seg)
    if bq: ps=bq+ps
    txt='\n\n'.join(ps) if len(ps)>=3 else seg
    txt=_html.unescape(re.sub(r'(?s)<[^>]+>',' ',txt))
    return re.sub(r'\s+',' ',txt).strip()

def cache_entry(x):
    CACHE.mkdir(parents=True,exist_ok=True)
    f=CACHE/f"{x['id']}.json"
    if f.exists():
        try: c=json.loads(f.read_text())
        except Exception: c=None
        if c and (c.get('url')==x.get('url') or c.get('feed_url')==x.get('url')):
            if c.get('status') in ('ok','thin'): return c,True
            try: age=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(c.get('fetched_at',''))).total_seconds()
            except Exception: age=1e9
            if c.get('status')=='error':
                # Classified anti-bot blocks and paywalls are states, not transient
                # failures: they never re-enter the automatic refetch pool. Only a
                # genuinely new signal about the route (the feed item's URL changed,
                # so the url match above fails, or a manual re-fetch) re-opens it.
                # Generic errors are transient candidates: they double their TTL per
                # consecutive failure, capped at one week.
                if c.get('block') in ('bot-block','paywall'): return c,True
                ttl=min(3600*(2**int(c.get('fails',0))),604800)
                if age<ttl: return c,True
    return None,False

def save_entry(x,status,text,note='',kind=None):
    f=CACHE/f"{x['id']}.json"
    fails=0
    old=None
    if f.exists():
        try: old=json.loads(f.read_text())
        except Exception: old=None
    if status=='error' and old:
        fails=int(old.get('fails',0))+1
        # A failed refetch must not downgrade valid content to error. Feed
        # URLs drift (tracking params, .html suffixes), which re-opens the
        # fetch for a story whose text we already hold; when that refetch
        # fails, keep the ok/thin entry with its original fetch stamp,
        # record the failed attempt visibly, and bind the drifted URL via
        # feed_url so later passes hit the cache instead of retrying.
        if old.get('status') in ('ok','thin') and old.get('text'):
            old['feed_url']=x.get('url')
            old['refetch_error']=(note or 'fetch failed')[:160]
            old['refetch_error_at']=dt.datetime.now(dt.timezone.utc).isoformat()
            if kind: old['refetch_block']=kind
            old['fails']=fails
            f.write_text(json.dumps(old,ensure_ascii=False))
            return
    d={'url':x.get('url'),'fetched_at':dt.datetime.now(dt.timezone.utc).isoformat(),'status':status,'note':note,'text':text[:MAX_TEXT]}
    if kind: d['block']=kind
    if fails: d['fails']=fails
    f.write_text(json.dumps(d,ensure_ascii=False))

def _dom_of(url):
    try: return url.split('/')[2].lower()
    except Exception: return ''

def enrich_sources(xs):
    stats={'cache_hit':0,'fetched_ok':0,'fetched_thin':0,'fetch_error':0,'budget_skipped':0,'circuit_skipped':0}
    start=time.monotonic(); fetches=0; domfails=Counter(); circuit=set()
    for x in xs:
        if x['id'] in CACHE_WITHHELD: continue
        url=x.get('url','')
        if not url.startswith('http'): SOURCES[x['id']]={}; stats['fetch_error']+=1; continue
        c,cached=cache_entry(x)
        if cached: SOURCES[x['id']]=c; stats['cache_hit']+=1; continue
        dom=_dom_of(url)
        if dom in circuit:
            SOURCES[x['id']]={'status':'error','block':'bot-block','note':'skipped: circuit open for this domain this pass'}; stats['circuit_skipped']+=1; continue
        if fetches>=MAX_FETCHES or time.monotonic()-start>FETCH_BUDGET_S:
            SOURCES[x['id']]={}; stats['budget_skipped']+=1; continue
        fetches+=1; time.sleep(FETCH_DELAY_S)
        body,err,kind=None,None,None
        for attempt in (1,2):
            try: body,err,kind=fetch_url(url)
            except Exception as e: body,err,kind=None,str(e)[:160],'error'
            if body: break
            time.sleep(FETCH_DELAY_S)
        if not body:
            save_entry(x,'error','',err or 'fetch failed',kind); SOURCES[x['id']]={'status':'error','block':kind}; stats['fetch_error']+=1
            if kind in ('bot-block','paywall'):
                domfails[dom]+=1
                if domfails[dom]>=4: circuit.add(dom)
            continue
        text=html_to_text(body)
        if text:
            probe=text[:2000]; bad=sum(1 for ch in probe if (ord(ch)<32 and ch not in '\n\t') or ord(ch)==0xfffd)
            if bad/max(len(probe),1)>0.05:
                save_entry(x,'error','','non-text or compressed response body'); SOURCES[x['id']]={'status':'error'}; stats['fetch_error']+=1; continue
        if len(text)<400:
            kind2=classify_block(body,None)
            if kind2=='paywall':
                save_entry(x,'thin',text,'paywall markers in page','paywall'); SOURCES[x['id']]={'status':'thin','text':text,'block':'paywall'}
            else:
                save_entry(x,'thin',text,'extracted text under 400 chars'); SOURCES[x['id']]={'status':'thin','text':text}
            stats['fetched_thin']+=1
        else:
            save_entry(x,'ok',text); SOURCES[x['id']]={'status':'ok','text':text}; stats['fetched_ok']+=1
    print('Source fetch: '+', '.join(f'{k}={v}' for k,v in stats.items()))

def sentences_of(text):
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9"“\'])',text) if s.strip()]

def words_of(s): return re.findall(r"[a-zA-Z][a-zA-Z\-']+",s)

def summarize_article(text,title):
    cand=[]
    for i,s in enumerate(sentences_of(text)):
        s=re.sub(r'\s+',' ',s).strip(); w=words_of(s)
        if not (8<=len(w)<=55) or JUNK.search(s) or s.isupper(): continue
        cand.append((i,s))
    if len(cand)<3: return None
    freq=Counter(w for w in (w.lower() for w in words_of(text)) if w not in STOPWORDS and len(w)>3)
    if not freq: return None
    maxf=max(freq.values()); twords={w.lower() for w in words_of(title)}-STOPWORDS
    scored=[]
    for i,s in cand:
        ws=[w.lower() for w in words_of(s)]
        sc=sum(freq.get(w,0)/maxf for w in ws)/len(ws)+0.6/(1+i*0.15)+0.25*len(twords&set(ws))/max(1,len(twords) or 1)
        scored.append((sc,i,s))
    early=[x for x in scored if x[1]<12] or scored
    prose_pick=sorted(sorted(early,key=lambda x:-x[0])[:3],key=lambda x:x[1])
    used={i for _,i,_ in prose_pick}
    hl=[]; seen=[]
    for sc,i,s in sorted((x for x in scored if x[1] not in used),key=lambda x:-x[0]):
        key={w.lower() for w in words_of(s)}-STOPWORDS
        if any(len(key&k)/max(1,len(key|k))>0.6 for k in seen): continue
        seen.append(key); hl.append((i,s))
        if len(hl)>=8: break
    def trim(s):
        return (s[:237].rsplit(' ',1)[0]+'…') if len(s)>240 else s
    prose=[trim(s) for _,_,s in prose_pick]
    highlights=[trim(s) for _,s in sorted(hl)] if len(hl)>=3 else []
    return {'prose':prose,'highlights':highlights}

def rich_summary(x):
    e=SOURCES.get(x.get('id')) or {}
    base=esc(x.get('summary'))
    base=re.sub(r'^TLDR AI selected this story in its latest issue:\s*','',base)
    base=base+' ' if base else ''
    text=(base+(e.get('text','') if e.get('status') in ('ok','thin') else '')).strip()
    if len(text)<200: return None
    return summarize_article(text[:MAX_TEXT],x.get('feed_title') or x.get('title',''))

def esc(text): return re.sub(r'\s+',' ',str(text or '')).strip()

def md_label(text):
    return esc(text).replace('[','').replace(']','')
def corpus_text(x): return ((x.get('feed_title') or x.get('title',''))+' '+x.get('title','')+' '+x.get('summary','')).lower()
def match(xs,terms): return [x for x in xs if any(t in corpus_text(x) for t in terms)]
def fmt_date(value): return (value or '')[:10] or dt.date.today().isoformat()
def metadata(kind,created,updated,confidence='medium',tags=()):
    tag_line=' '.join(f'`{t}`' for t in tags)
    return f'_type: {kind} · created: {created} · updated: {updated} · confidence: {confidence}_\n\n{tag_line}'.rstrip()

def compute_new():
    global NEW_IDS,NEW_STORIES,LATEST_DAY
    snaps=sorted(RAW.glob('*.json'))
    if not snaps: return
    latest=json.loads(snaps[-1].read_text()); LATEST_DAY=latest.get('generated_at','')[:10]
    latest_ids={x.get('id') for x in latest.get('items',[]) if x.get('id')}
    prev=set()
    for q in snaps[:-1]:
        prev.update(x.get('id') for x in json.loads(q.read_text()).get('items',[]) if x.get('id'))
    NEW_IDS=latest_ids-prev
    by_id={}
    for q in snaps:
        for x in json.loads(q.read_text()).get('items',[]):
            if x.get('id'): by_id[x['id']]=safe_receipt(x)
    NEW_STORIES=sorted((by_id[i] for i in NEW_IDS if i in by_id),key=lambda x:-x.get('score',0))
    seen_keep=set(); remapped=[]
    for x in NEW_STORIES:
        kid=MERGED.get(x['id'],{}).get('to',x['id'])
        if kid in seen_keep or kid not in by_id or kid in EDITORIAL_EXCLUSIONS: continue
        seen_keep.add(kid); remapped.append(by_id[kid])
    NEW_STORIES=remapped
    state={'generated_at':latest.get('generated_at',''),'stories':[{'id':x['id'],'title':short_title(x),'source':x.get('source',''),'url':x.get('url','')} for x in NEW_STORIES]}
    (WIKI/'new.json').write_text(json.dumps(state,ensure_ascii=False,indent=1))

from urllib.parse import urlsplit,parse_qsl,urlencode
def canon_url(u):
    u=(u or '').strip()
    if not u: return ''
    u=u.split('#')[0]
    try: parts=urlsplit(u)
    except Exception: return u.lower().rstrip('/')
    host=parts.netloc.lower()
    if host.startswith('www.'): host=host[4:]
    path=parts.path.rstrip('/') or '/'
    q=''
    if host=='news.ycombinator.com':
        q=urlencode([(k,v) for k,v in parse_qsl(parts.query) if k=='id'])
    elif host.endswith('youtube.com'):
        q=urlencode([(k,v) for k,v in parse_qsl(parts.query) if k=='v'])
    return f'{host}{path}'+(f'?{q}' if q else '')

def _ttoks(t):
    return set(re.sub(r'[^a-z0-9 ]',' ',(t or '').lower()).split())

def url_specific(cu):
    p=cu.split('?',1)[0]; i=p.find('/')
    if i<0: return False
    path=p[i:]; segs=[s for s in path.split('/') if s]
    return len(segs)>=2 and len(path)>=12

def titles_alike(a,b):
    ta,tb=_ttoks(a),_ttoks(b)
    if not ta or not tb: return False
    inter=len(ta&tb); small=min(len(ta),len(tb))
    return inter/max(1,len(ta|tb))>=0.5 or (small>=2 and inter/small>=0.8)

def load_stories():
    rows={}
    for p in sorted(RAW.glob('*.json')):
        data=json.loads(p.read_text()); seen_at=data.get('generated_at','')
        for raw in data.get('items',[]):
            if raw.get('id') in EDITORIAL_EXCLUSIONS or raw.get('id') in ALIASES: continue
            x=dict(safe_receipt(raw)); key=x.get('id') or re.sub(r'\W+',' ',x.get('title','').lower()).strip()
            if key not in rows:
                x['first_seen']=seen_at; x['last_seen']=seen_at; rows[key]=x
            else:
                old=rows[key]; old['last_seen']=max(old.get('last_seen',''),seen_at)
                if len(esc(x.get('summary'))) > len(esc(old.get('summary'))): old['summary']=x['summary']
                if x.get('score',0)>old.get('score',0): old['score']=x['score']; old['comments']=x.get('comments',0)
    by_url={}
    for key,x in rows.items():
        cu=canon_url(x.get('url'))
        if cu: by_url.setdefault(cu,[]).append(key)
    for cu,keys in by_url.items():
        if len(keys)<2: continue
        keys.sort(key=lambda k:(rows[k].get('first_seen',''),k))
        keep=rows[keys[0]]
        for k in keys[1:]:
            dup=rows[k]
            if not titles_alike(keep.get('feed_title') or keep.get('title'), dup.get('feed_title') or dup.get('title')) and not url_specific(cu): continue
            if dup.get('id') and keep.get('id'): MERGED[dup['id']]={'to':keep['id'],'title':short_title(dup)}
            keep['last_seen']=max(keep.get('last_seen',''),dup.get('last_seen',''))
            keep['first_seen']=min(keep.get('first_seen',''),dup.get('first_seen',''))
            if len(esc(dup.get('summary')))>len(esc(keep.get('summary'))): keep['summary']=dup['summary']
            if dup.get('score',0)>keep.get('score',0): keep['score']=dup['score']; keep['comments']=dup.get('comments',0)
            del rows[k]
    xs=list(rows.values()); stamp=max((x.get('last_seen','') for x in xs),default='')
    MERGED.update({a:{'to':i,'title':NOTES[i][0]} for a,i in ALIASES.items()})
    red=[{'from':k,'to':v['to'],'title':v['title']} for k,v in sorted(MERGED.items())]
    # Preserve pre-existing redirects: history can outlive the snapshots the merge is derived from.
    redfile=RAW.parent/'redirects.json'
    try:
        old=json.loads(redfile.read_text())
        have={r['from'] for r in red}
        red += [r for r in old if r.get('from') not in have]
        red.sort(key=lambda r:r['from'])
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    redfile.write_text(json.dumps(red,ensure_ascii=False,indent=1))
    return xs,stamp

def story_summary(x):
    r=RICH.get(x.get('id'))
    if r and r['prose']: return r['prose'] if isinstance(r['prose'],str) else r['prose'][0]
    desc=esc(x.get('summary')); title=esc(x.get('feed_title') or x.get('title')); dtitle=esc(x.get('title'))
    desc=re.sub(r'^TLDR AI selected this story in its latest issue:\s*','',desc)
    desc=re.sub(r'^[A-Z][^.:]{1,50} :\s+','',desc)
    basetitle=re.sub(r'\s*\([^()]{1,60}\)\s*$','',title)
    for t in (title,basetitle):
        if t and desc.lower().startswith(t.lower()):
            desc=desc[len(t):].lstrip(' \u2014\u2013-:|'); break
    desc=strip_headline_repeat(desc,title)
    if desc and desc.lower()!=title.lower() and len(desc)>35:
        desc=re.sub(r'^(?:[A-Z][^:]{1,60} / [^:]{1,60} :\s*)', '', desc)
        sentences=re.split(r'(?<=[.!?])\s+',desc)
        picked=' '.join(sentences[:2]).strip()
        if len(picked)>520: picked=picked[:517].rsplit(' ',1)[0]+'…'
        return picked if re.search(r"[.!?…][\"'‘’“”)]?$",picked) else picked+'.'
    return f'{dtitle}. {x.get("source","The source feed")} selected it as an AI-relevant development.'

def related(x):
    e=[slug for slug,(_,_,terms,_) in ENTITY_DEFS.items() if any(t in corpus_text(x) for t in terms)]
    c=[slug for slug,(_,terms,_) in CONCEPTS.items() if any(t in corpus_text(x) for t in terms)]
    return e,c

def story_link(x,base='..'): return f'[{md_label(x["title"])}]({base}/summaries/{x["id"]}.md)'
def entity_link(slug,base='..'): return f'[{ENTITY_DEFS[slug][0]}]({base}/entities/{slug}.md)'
def concept_link(slug,base='..'): return f'[{CONCEPTS[slug][0]}]({base}/concepts/{slug}.md)'

def event_line(x,base='..'):
    ents,concepts=related(x); links=[story_link(x,base)]+[entity_link(s,base) for s in ents]+[concept_link(s,base) for s in concepts]
    summary=story_summary(x)
    if len(summary)>260: summary=summary[:257].rsplit(' ',1)[0]+'…'
    lock=mark(x.get('id'))
    return f'- **{fmt_date(x.get("first_seen"))}** - {summary} ('+' · '.join(links)+')'+lock

PAYWALLED=set()
SOURCE_CAT={}
def mark(i):
    c=SOURCE_CAT.get(i)
    return ' 🔒' if c=='paywall' else (' ⚠' if c in ('thin','unreadable','unknown') else '')

X_GROK='X (from Grok Bot)'  # unverified X leads forwarded by Oscar; label fixed by user (2026-12-01)
def x_grok_ids():
    # Stories whose authored summary cites the X (from Grok Bot) source.
    ids=set()
    for f in (ROOT/'raw'/'llm').glob('*.json'):
        if f.name.startswith(('digest-','weekly-')): continue
        try:
            if X_GROK in f.read_text(): ids.add(f.stem)
        except Exception: pass
    return ids
def x_grok_in_digest(day):
    f=ROOT/'raw'/'llm'/f'digest-{day}.json'
    try: return X_GROK in f.read_text()
    except Exception: return False

def build_feeds(xs):
    import sys; sys.path.insert(0,str(ROOT/'src'))
    from update_feed import SOURCES as FEEDS
    urls=dict(FEEDS); urls['Hacker News']='https://news.ycombinator.com/'; urls['TLDR AI']='https://tldr.tech/ai'
    cnt=Counter(x.get('source','?') for x in xs); last={}
    for x in xs: last[x.get('source','?')]=max(last.get(x.get('source','?'),''),x.get('first_seen','') or '')
    names=list(urls)+[n for n in cnt if n not in urls]
    rows=[{'name':n,'url':urls.get(n,''),'stories':cnt.get(n,0),'last':fmt_date(last[n]) if n in last and last[n] else ''} for n in names]
    _xi=x_grok_ids()
    if _xi:
        _xs=[x for x in xs if x.get('id') in _xi]
        rows.append({'name':X_GROK,'url':'','stories':len(_xs),'last':max((fmt_date(x.get('first_seen')) for x in _xs if x.get('first_seen')),default='')})
    rows.sort(key=lambda r:(-r['stories'],r['name'].lower()))
    (WIKI/'feeds.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1))

SIGNAL_START='2026-10-01'
def build_signal(xs):
    """Daily Signal: authored picks (raw/llm/signal-<day>.json) + computed read time and accessibility counts."""
    out={}
    created=first_observed_days()
    for p in (WIKI/'summaries').glob('*.md'):
        m=re.search(r'created: (\d{4}-\d{2}-\d{2})',p.read_text())
        if m: created.setdefault(p.stem,m.group(1))
    titles={x['id']:x['title'] for x in xs}
    for f in sorted((ROOT/'raw'/'llm').glob('signal-*.json')):
        try: s=json.loads(f.read_text())
        except Exception: continue
        day=s.get('date') or f.stem.replace('signal-','')
        ids=[i for i,dd in created.items() if dd==day and i in titles]
        cats=Counter(SOURCE_CAT.get(i,'unknown') for i in ids)
        picks=[]
        for pk in s.get('picks',[]):
            i=pk['id']
            try: n=len(json.loads((ROOT/'raw'/'cache'/'sources'/f'{i}.json').read_text()).get('text',''))
            except Exception: n=0
            mins=max(1,round(n/1100)) if n else 1
            picks.append({'id':i,'title':short_title(next((x for x in xs if x['id']==i),{'title':titles.get(i,i)})),'front':pk.get('front',''),'source':pk.get('source',''),'minutes':mins,'why':pk.get('why',''),'cat':SOURCE_CAT.get(i,'unknown')})
        out[day]={'status':s.get('status','final'),'picks':picks,'reserve':s.get('reserve'),'total':len(ids),'ok':cats.get('ok',0),'paywall':cats.get('paywall',0),'unreadable':cats.get('unreadable',0)+cats.get('unknown',0),'thin':cats.get('thin',0)}
    (WIKI/'signal_data.json').write_text(json.dumps(out,ensure_ascii=False,indent=1,sort_keys=True))

def build_summaries(xs,stamp):
    PAYWALLED.clear(); SOURCE_CAT.clear()
    out=WIKI/'summaries'; out.mkdir(exist_ok=True)
    valid=set()
    for x in xs:
        valid.add(f'{x["id"]}.md'); ents,concepts=related(x); tags=[x.get('source','source').lower().replace(' ','-')]+ents+concepts
        related_links=[entity_link(s) for s in ents]+[concept_link(s) for s in concepts]
        meta=metadata('news-summary',fmt_date(x.get('first_seen')),fmt_date(stamp),('low' if x['id']=='42b1bb8724a3' else 'high'),tags)
        src_url=SOURCES.get(x['id'],{}).get('url') or x['url']
        source=f'[Read the original story]({src_url})'
        if x['id'] in NOTES: source='Source link withheld by editorial policy.'
        elif x.get('newsletter_url'): source+=f' · [TLDR AI issue]({x["newsletter_url"]})'
        r=None; llm=False; other_source_read=False; lf=ROOT/'raw'/'llm'/f"{x['id']}.json"
        if lf.exists():
            try:
                d=json.loads(lf.read_text())
                other_source_read=d.get('supplemental_reading') is True
                if d.get('prose'): r={'prose':d['prose'],'highlights':d.get('highlights',[])}; llm=True
            except Exception: r=None
        if x['id'] in NOTES: r={'prose':NOTES[x['id']][2],'highlights':[]}
        if r is None: r=rich_summary(x)
        RICH[x['id']]=r
        if r:
            prose=r['prose'] if isinstance(r['prose'],str) else '\n\n'.join(r['prose'])
            hl='\n\n## Highlights\n\n'+'\n'.join(f'- {h}' for h in r['highlights']) if r['highlights'] else ''
            summary_sec=prose+hl
        else: summary_sec=story_summary(x)
        st=SOURCES.get(x['id'],{})
        dom=re.sub(r'^www\.','',urlsplit(st.get('url') or x.get('url') or '').netloc)
        sstat=st.get('status')
        if sstat in ('thin','error'):
            if dom in PAYWALL_DOMAINS:  # label paywall only for the verified registry; fetcher 'paywall' markers alone are not verification
                cat='paywall'; summary_sec+='\n\n_The original source is behind a paywall._'; PAYWALLED.add(x['id'])
            elif sstat=='thin':
                cat='thin'; summary_sec+='\n\n_Only a short excerpt of the source could be read._'
            else:
                cat='unreadable'
                note='_The full source text could not be retrieved (blocked or unreadable page).'
                summary_sec+='\n\n'+(note+'_' if other_source_read else note[:-1]+'; this summary is based on the feed excerpt._')
        elif sstat=='ok': cat='ok'
        elif x['id'] in CACHE_WITHHELD: cat='withheld'
        else: cat='unknown'
        SOURCE_CAT[x['id']]=cat
        text=f'# {x["title"]}\n\n{meta}\n\n## Summary\n\n{summary_sec}\n\n## Source\n\n{source}\n\n## Related pages\n\n'+((' · '.join(related_links)) if related_links else '_No related entity or concept page yet._')+'\n'
        (out/f'{x["id"]}.md').write_text(text)
    for p in out.glob('*.md'):
        if p.name not in valid: p.unlink()
    (WIKI/'source_status.json').write_text(json.dumps(SOURCE_CAT,sort_keys=True))
    build_feeds(xs)

def build_entities(xs,stamp):
    out=WIKI/'entities'; out.mkdir(exist_ok=True)
    for _p in out.glob('*.md'):
        if _p.stem not in ENTITY_DEFS: _p.unlink()
    for slug,(name,kind,terms,overview) in ENTITY_DEFS.items():
        hits=sorted(match(xs,terms),key=lambda x:(x.get('first_seen',''),x.get('score',0)),reverse=True)
        tags=['entity',slug]+sorted({c for x in hits for c in related(x)[1]})[:4]
        created=min((fmt_date(x.get('first_seen')) for x in hits),default=fmt_date(stamp))
        if not hits:
            (out/f'{slug}.md').unlink(missing_ok=True); continue
        lines='\n'.join(event_line(x) for x in hits)
        (out/f'{slug}.md').write_text(f'# {name}\n\n{metadata(kind,created,fmt_date(stamp),"medium",tags)}\n\n## Overview\n\n{overview}\n\n## Timeline\n\n{lines}\n')

def build_concepts(xs,stamp):
    out=WIKI/'concepts'; out.mkdir(exist_ok=True)
    sec_refs=digest_section_refs()
    for slug,(title,terms,overview) in CONCEPTS.items():
        hits=sorted(match(xs,terms),key=lambda x:(x.get('first_seen',''),x.get('score',0)),reverse=True)
        entities=Counter(e for x in hits for e in related(x)[0])
        links=' · '.join(entity_link(e) for e,_ in entities.most_common(8)) or '_No linked entities yet._'
        timeline='\n'.join(event_line(x) for x in hits[:30]) or '_No matching events in the current corpus._'
        created=min((fmt_date(x.get('first_seen')) for x in hits),default=fmt_date(stamp))
        srefs=sec_refs.get(slug,[])
        ref_block='\n'.join(f'- [{t}]({pg}#{_slugify(t)}) — {lb}' for pg,lb,t in srefs) or '_Not yet referenced by any briefing section._'
        (out/f'{slug}.md').write_text(f'# Concept: {title}\n\n{metadata("concept",created,fmt_date(stamp),"medium",["concept",slug])}\n\n## Overview\n\n{overview}\n\n## In the briefings\n\n{ref_block}\n\n## Related entities\n\n{links}\n\n## Timeline\n\n{timeline}\n')

def build_comparisons(xs,stamp):
    out=WIKI/'comparisons'; out.mkdir(exist_ok=True)
    for slug,(title,a,b,overview) in COMPARISONS.items():
        left=sorted(match(xs,a),key=lambda x:(x.get('first_seen',''),x.get('score',0)),reverse=True)[:20]
        right=sorted(match(xs,b),key=lambda x:(x.get('first_seen',''),x.get('score',0)),reverse=True)[:20]
        all_hits={x['id']:x for x in left+right}.values(); created=min((fmt_date(x.get('first_seen')) for x in all_hits),default=fmt_date(stamp))
        l='\n'.join(event_line(x) for x in left) or '_No current signals._'; r='\n'.join(event_line(x) for x in right) or '_No current signals._'
        ltitle,rtitle=(title.split(' vs ',1)+['Evidence B'])[:2]
        (out/f'{slug}.md').write_text(f'# Comparison: {title}\n\n{metadata("comparison",created,fmt_date(stamp),"medium",["comparison",slug])}\n\n## Overview\n\n{overview}\n\n## {ltitle}\n\n{l}\n\n## {rtitle}\n\n{r}\n')

def prose_links(items,limit=4):
    chosen=sorted(items,key=lambda x:(x.get('source')!='Hacker News', x.get('score',0)),reverse=True)[:limit]
    if not chosen: return 'The current corpus has no matching story for this theme.'
    parts=[]
    for group in group_sources(chosen):
        # Prefer the fuller authored account; keep every original index link.
        x=max(group,key=lambda item:len(story_summary(item)))
        t=complete_excerpt(story_summary(x),x.get('title') or x.get('feed_title') or 'Untitled item')
        links=[]
        for n,item in enumerate([x]+[g for g in group if g['id']!=x['id']]):
            label='read more' if n==0 else 'same source, alternate index'
            links.append(f"[{label}](../summaries/{item['id']}.md){mark(item.get('id'))}")
        parts.append(f"{t} ({'; '.join(links)}).")
    return '\n\n'.join(parts)

def build_weekly(xs,stamp):
    # Regenerate every week present in the corpus, so style fixes apply retroactively.
    # Weeks follow the same first-observed Europe/Madrid days as the dailies.
    first=first_observed_days()
    groups={}
    for x in xs:
        try: iso=dt.date.fromisoformat(first.get(x.get('id'),fmt_date(x.get('first_seen')))).isocalendar()
        except Exception: continue
        groups.setdefault((iso[0],iso[1]),[]).append(x)
    (WIKI/'weekly').mkdir(exist_ok=True)
    for (yr,wk),week in sorted(groups.items()):
        slug=f'{yr}-W{wk:02d}'
        _write_weekly(slug,week,stamp)

def _write_weekly(slug,week,stamp):
    # Authored, week-specific sections (raw/llm/weekly-<slug>.json, schema 3)
    # win when present: the pass writes what genuinely mattered THAT week.
    wdigest=None
    wf=ROOT/'raw'/'llm'/f'weekly-{slug}.json'
    if wf.exists():
        try: wdigest=json.loads(wf.read_text())
        except Exception: wdigest=None
    themes=[]
    for concept_slug,(label,terms,_) in CONCEPTS.items():
        hits=sorted(match(week,terms),key=lambda x:x.get('score',0),reverse=True)
        if hits: themes.append((len(hits),concept_slug,label,hits))
    themes.sort(reverse=True)
    title=f'Week {slug}'
    sections=[]; used=set()
    if wdigest and wdigest.get('sections'):
        by_id={x.get('id'):x for x in week}
        for sec in (wdigest.get('sections') or []):
            fresh=[by_id[i] for i in sec.get('stories',[]) if i in by_id and i not in used]
            if not fresh and not (sec.get('verified_source_notes') is True and not sec.get('stories') and (sec.get('intro') or '').strip()): continue
            for x in fresh: used.add(x.get('id'))
            cslugs=[_concept_slug_name(c)[0] for c in (sec.get('concepts') or [])]
            cslugs=[c for c in cslugs if c in CONCEPTS]
            clinks=('Concepts: '+' · '.join(concept_link(c) for c in cslugs)) if cslugs else ''
            blurb=(sec.get('intro') or '').strip()
            sections += [f"## {sec.get('title','Section')}",""] + ([clinks,""] if clinks else []) + ([blurb,""] if blurb else []) + ([prose_links(fresh,limit=len(fresh)),''] if fresh else [])
    else:
      for _,concept_slug,label,hits in themes[:3]:
          fresh=[x for x in hits if x.get('id') not in used]
          if not fresh: continue
          for x in fresh: used.add(x.get('id'))
          entity_counts=Counter(e for x in fresh for e in related(x)[0])
          entity_refs=' · '.join(entity_link(e) for e,_ in entity_counts.most_common(4))
          opening=f'The most visible related entities are {entity_refs}. ' if entity_refs else ''
          sections += [f'## {label}','',opening+prose_links(fresh),'']
    safety=next((hits for _,slug_name,_,hits in themes if slug_name=='ai-safety-incidents'),[])
    agents=next((hits for _,slug_name,_,hits in themes if slug_name=='agentic-systems'),[])
    specialist=next((hits for _,slug_name,_,hits in themes if slug_name=='small-specialist-models'),[])
    tensions=[]
    if agents and safety: tensions.append('Faster agent deployment raises a control question: how much autonomy should systems receive before evaluation and observability catch up? ([Agentic systems](../concepts/agentic-systems.md) · [AI safety incidents and controls](../concepts/ai-safety-incidents.md))')
    if specialist and agents: tensions.append('General-purpose capability competes with smaller specialist systems on cost, latency and auditability. ([Small and specialist models](../concepts/small-specialist-models.md))')
    if match(week,['openai']) and match(week,['anthropic']): tensions.append('OpenAI and Anthropic continue to diverge and converge across products, enterprise positioning, evaluation and safety claims. ([OpenAI](../entities/openai.md) · [Anthropic](../entities/anthropic.md))')
    counts=Counter(x.get('source','?') for x in week)
    lead_lines=[]
    if wdigest:
        for para in (wdigest.get('lead') or [])[:2]: lead_lines += [para,'']
    body=[f'# {title}','',metadata('synthesis',fmt_date(stamp),fmt_date(stamp),'medium',['synthesis',slug.lower()]),'',f'Synthesis of {len(week)} unique stories first observed in {slug}. Each inline story link opens a generated summary with its original source.','']+lead_lines+sections+['## Tensions and open debates','']+([f'- {x}' for x in tensions] or ['- The corpus is still too small to identify a grounded tension this week.'])+['','## Coverage appendix','']+[f'- {k}: {v}' for k,v in counts.most_common()]
    (WIKI/'weekly').mkdir(exist_ok=True); (WIKI/'weekly'/f'{slug}.md').write_text('\n'.join(body)+'\n')


def update_index(stamp,xs):
    days=sorted((WIKI/'daily').glob('*.md'),reverse=True)
    summaries=sorted((WIKI/'summaries').glob('*.md'))
    date=dt.date.fromisoformat(fmt_date(stamp)); iso=date.isocalendar(); week=f'{iso.year}-W{iso.week:02d}'
    summary_target=summaries[0].name if summaries else ''
    lines=['# AI News Wiki','','A cumulative, cross-linked map of AI news. Every story has its own summary and original source.','',f'_Updated: `{stamp}` · {len(xs)} unique stories._','','## Explore','',f'- [Daily](daily/{days[0].name if days else "index.md"})',f'- [Weekly](weekly/{week}.md)',f'- [Stories](summaries/{summary_target})','- [Entities](entities/openai.md)','- [Concepts](concepts/agentic-systems.md)','','## Daily briefings','']+[f'- [{p.stem}](daily/{p.name})' for p in days]
    (WIKI/'index.md').write_text('\n'.join(lines)+'\n')

def strip_headline_repeat(desc,title):
    def norm(t): return re.sub(r'[^a-z0-9 ]',' ',(t or '').lower())
    parts=re.split(r'\s+\u2014\s+',desc,maxsplit=1)
    if len(parts)==2:
        a=set(norm(parts[0]).split()); b=set(norm(title).split())
        if len(a)>=4 and b and len(a&b)/len(a)>=0.6: return parts[1]
    return desc

def trim_blurb(text,cap=300):
    text=re.sub(r'\s+',' ',text or '').strip()
    sentences=re.split(r'(?<=[.!?])\s+',text)
    picked=' '.join(sentences[:2]).strip()
    if len(picked)>cap: picked=picked[:cap-1].rsplit(' ',1)[0]+'\u2026'
    return picked

def render_daily(day,items,generated):
    try:
        import datetime
        from zoneinfo import ZoneInfo
        generated=datetime.datetime.fromisoformat(generated).astimezone(ZoneInfo('Europe/Madrid')).strftime('%d %b %Y, %H:%M %Z')
    except Exception: pass
    lines=[f"# AI in the news - {day}","",f"Updated: `{generated}`","",
           ("Sources: Techmeme, Hacker News, Lobsters, Latent.Space, Stratechery, TLDR AI and "+X_GROK+"." if x_grok_in_digest(day) else "Sources: Techmeme, Hacker News, Lobsters, Latent.Space, Stratechery and TLDR AI."),""]
    lines.append(f'Digest drawn from {len(items)} feed entries first observed on {day}. Each inline story link opens a generated summary with its original source.')
    lines.append('')
    bf=ROOT/'raw'/'llm'/f"digest-{day}.json"
    digest=None
    if bf.exists():
        try:
            digest=json.loads(bf.read_text())
            lead=digest.get('lead') or digest.get('prose',[])[:1]
            for para in lead[:1]:
                lines.extend([para,""])
        except Exception: digest=None
    # Authored, day-specific sections (digest schema 3) win when present: the
    # pass writes what genuinely mattered THAT day instead of fixed taxonomy.
    authored=False
    if digest:
        secs=digest.get('sections') or []
        by_id={x.get('id'):x for x in items}
        used=set()
        for sec in secs:
            fresh=[by_id[i] for i in sec.get('stories',[]) if i in by_id and i not in used]
            if not fresh and not (sec.get('verified_source_notes') is True and not sec.get('stories') and (sec.get('intro') or '').strip()): continue
            for x in fresh: used.add(x.get('id'))
            blurb=(sec.get('intro') or '').strip()
            cslugs=[_concept_slug_name(c)[0] for c in (sec.get('concepts') or [])]
            cslugs=[c for c in cslugs if c in CONCEPTS]
            clinks=('Concepts: '+' · '.join(concept_link(c) for c in cslugs)) if cslugs else ''
            block=[f"## {sec.get('title','Section')}",""] + ([clinks,""] if clinks else []) + ([blurb,""] if blurb else []) + ([prose_links(fresh,limit=len(fresh)),''] if fresh else [])
            lines.extend(block)
            authored=True
    if not authored:
        themes=[]
        for concept_slug,(label,terms,_) in CONCEPTS.items():
            hits=sorted(match(items,terms),key=lambda x:x.get('score',0),reverse=True)
            if hits: themes.append((len(hits),concept_slug,label,hits))
        themes.sort(reverse=True)
        used=set()
        for _,concept_slug,label,hits in themes[:4]:
            fresh=[x for x in hits if x.get('id') not in used]
            if not fresh: continue
            for x in fresh: used.add(x.get('id'))
            entity_counts=Counter(e for x in fresh for e in related(x)[0])
            entity_refs=' · '.join(entity_link(e) for e,_ in entity_counts.most_common(4))
            opening=f'The most visible related entities are {entity_refs}. ' if entity_refs else ''
            lines.extend([f'## {label}','',opening+prose_links(fresh),''])
    counts=Counter(i.get('source','?') for i in items)
    lines.extend(["## Sources",""])
    lines.extend([f"- {k}: {v} feed entries" for k,v in counts.most_common()])
    lines.extend(["",f"_{sum(counts.values())} feed entries processed this day. Each briefing link opens the full story page; the complete list lives under Stories._",""])
    return "\n".join(lines).rstrip()+"\n"

def first_observed_days():
    # The Europe/Madrid day each story was FIRST observed. Stories lingering in a
    # feed for several days do not reappear in later digests.
    from zoneinfo import ZoneInfo
    madrid=ZoneInfo('Europe/Madrid')
    first={}
    for p in sorted(RAW.glob('*.json')):
        data=json.loads(p.read_text()); gen=data.get('generated_at','')
        try:
            day=dt.datetime.fromisoformat(gen.replace('Z','+00:00')).astimezone(madrid).date().isoformat()
        except Exception:
            day=gen[:10]
        for raw in data.get('items',[]):
            key=raw.get('id')
            if key and key not in first: first[key]=day
    return first

def build_daily():
    # A story belongs to exactly one daily: the Europe/Madrid day it was FIRST observed.
    from zoneinfo import ZoneInfo
    madrid=ZoneInfo('Europe/Madrid')
    days={}; stamps={}; first=first_observed_days()
    for p in sorted(RAW.glob('*.json')):
        data=json.loads(p.read_text()); gen=data.get('generated_at','')
        try:
            day=dt.datetime.fromisoformat(gen.replace('Z','+00:00')).astimezone(madrid).date().isoformat()
        except Exception:
            day=gen[:10]
        if not re.match(r'\d{4}-\d{2}-\d{2}',day): continue
        stamps[day]=max(stamps.get(day,''),gen)
        for raw in data.get('items',[]):
            x=dict(safe_receipt(raw)); key=x.get('id')
            if not key: continue
            if key in EDITORIAL_EXCLUSIONS or key in ALIASES or first.get(key)!=day: continue
            rows=days.setdefault(day,{})
            if key not in rows: rows[key]=x
            else:
                old=rows[key]
                if x.get('score',0)>old.get('score',0): old['score']=x['score']; old['comments']=x.get('comments',0)
                if len(esc(x.get('summary'))) > len(esc(old.get('summary'))): old['summary']=x['summary']
    (WIKI/'daily').mkdir(exist_ok=True)
    for stale in (WIKI/'daily').glob('*.md'):
        if stale.stem not in days: stale.unlink()
    for day,rows in sorted(days.items()):
        (WIKI/'daily'/f"{day}.md").write_text(render_daily(day,list(rows.values()),stamps[day]))

TITLE_OVERRIDES={}
_to=ROOT/'raw'/'llm'/'titles.json'
if _to.exists():
    try: TITLE_OVERRIDES=json.loads(_to.read_text())
    except Exception: TITLE_OVERRIDES={}

def short_title(x):
    """Succinct display title: editorial override, else original-style trim of the feed title. Never touches ids."""
    sid=x.get('id','')
    if sid in WITHHELD: return NOTES[ALIASES.get(sid,sid)][0]
    t=TITLE_OVERRIDES.get(sid)
    if t: return t
    t=(x.get('title') or '').strip()
    t=re.sub(r'^(Sources?|Report|Exclusive|Rumou?r):\s+','',t)
    m=re.search(r'\s*\(([A-Za-z][^()]{0,58})\)\s*$',t)
    if m:
        inner=m.group(1)
        if '/' in inner or re.match(r'^[A-Z][A-Za-z0-9.&+]*(?: [A-Za-z0-9.&+]+){0,3}$',inner):
            t=t[:m.start()].rstrip()
    return t or (x.get('title') or '').strip()

def main():
    xs,stamp=load_stories(); compute_new()
    for x in xs:
        t=short_title(x); x['feed_title']=x.get('title',''); x['title']=t
    enrich_sources(xs); build_summaries(xs,stamp); render_reviewed_spanish(); build_signal(xs); build_daily(); build_entities(xs,stamp); build_concepts(xs,stamp); build_weekly(xs,stamp); update_index(stamp,xs)
    print(f'Regenerated summaries and contextual pages from {len(xs)} unique stories')
if __name__=='__main__': main()
