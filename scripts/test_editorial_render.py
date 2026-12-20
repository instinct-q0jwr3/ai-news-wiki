import unittest
from editorial_render import complete_excerpt, group_sources

class EditorialTests(unittest.TestCase):
    def test_ft_gift_share_token_is_removed(self):
        from editorial_safety import sanitize_feed_urls
        base='https://www.ft.com/content/example'
        raw={'url':base+'?sharetype=gift&token=example&x=keep'}
        self.assertEqual(sanitize_feed_urls(raw)['url'],base+'?x=keep')
        other={'url':'https://example.com/article?sharetype=gift&token=example'}
        self.assertEqual(sanitize_feed_urls(other),other)
    def test_no_character_cut(self):
        text='A complete sentence with a source caveat. '+('Additional grounded context. '*30)
        self.assertEqual(complete_excerpt(text),text.strip())
    def test_no_dangling_next_paragraph(self):
        self.assertEqual(complete_excerpt('A complete paragraph.\n\nHis next argument is here.'),'A complete paragraph. His next argument is here.')
    def test_duplicate_source_preserves_references(self):
        rows=[{'id':'a','url':'https://www.example.com/report/?utm_source=x'}, {'id':'b','url':'https://example.com/report#section'}]
        groups=group_sources(rows)
        self.assertEqual(len(groups),1)
        self.assertEqual([i['id'] for i in groups[0]],['a','b'])
    def test_incomplete_feed_fragment(self):
        self.assertEqual(complete_excerpt('Known fact. The rest is cut…'), 'Known fact. The remaining source excerpt is incomplete.')
        self.assertIn('incomplete',complete_excerpt('https://example.com/cut...', 'A source title'))
    def test_renderer_emits_one_narrative_and_keeps_both_links(self):
        import derive
        from unittest.mock import patch
        rows=[{'id':'one','url':'https://example.com/study','source':'Hacker News'},
              {'id':'two','url':'https://example.com/study','source':'Techmeme'}]
        text='A study result. Its legal limits remain explicit.'
        with patch.object(derive,'story_summary',return_value=text), patch.object(derive,'mark',return_value=''):
            rendered=derive.prose_links(rows)
        self.assertEqual(rendered.count(text),1)
        self.assertIn('one.md',rendered)
        self.assertIn('two.md',rendered)
    def test_distinct_reports_remain(self):
        self.assertEqual(len(group_sources([{'id':'a','url':'https://example.com/a'},{'id':'b','url':'https://example.com/b'}])),2)
    def test_failed_refetch_preserves_valid_cache(self):
        import derive, json, tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            derive.CACHE=Path(tmp)
            x={'id':'story1','url':'https://example.com/a.html'}
            derive.save_entry(x,'ok','Valid article text that must survive a later failed refetch.')
            drifted={'id':'story1','url':'https://example.com/a?utm_source=feed'}
            derive.save_entry(drifted,'error','','fetch failed','error')
            c=json.loads((Path(tmp)/'story1.json').read_text())
            self.assertEqual(c['status'],'ok')
            self.assertIn('must survive',c['text'])
            self.assertEqual(c['feed_url'],drifted['url'])
            self.assertIn('refetch_error_at',c)
            self.assertEqual(c['fails'],1)
            hit,cached=derive.cache_entry(drifted)
            self.assertTrue(cached)
            self.assertEqual(hit['status'],'ok')
    def test_error_without_prior_content_still_records_error(self):
        import derive, json, tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            derive.CACHE=Path(tmp)
            derive.save_entry({'id':'story2','url':'https://example.com/b'},'error','','timeout','error')
            c=json.loads((Path(tmp)/'story2.json').read_text())
            self.assertEqual(c['status'],'error')
            self.assertNotIn('fails',c)
            self.assertEqual(c['text'],'')

    def test_i18n_hash_ignores_metadata_but_not_text(self):
        import i18n
        a='# T\n\n_type: news-summary · created: 2026-11-28 · updated: 2026-11-29 · confidence: high_\n\n## Summary\n\nHello world.\n\n## Related pages\n\n[X](../entities/x.md)\n'
        b=a.replace('updated: 2026-11-29','updated: 2026-11-30').replace('[X](../entities/x.md)','[Y](../entities/y.md)')
        c=a.replace('Hello world.','Hello there.')
        self.assertEqual(i18n.en_sha(a),i18n.en_sha(b))
        self.assertNotEqual(i18n.en_sha(a),i18n.en_sha(c))
    def test_i18n_pair_check_catches_lost_links_and_bullets(self):
        import i18n
        en='# T\n\n## Summary\n\nText.\n\n## Highlights\n\n- one\n- two\n\n## Source\n\n[Read](https://example.com/a)\n\n## Related pages\n\n_none_\n'
        ok='<!-- en-sha: abc123 -->\n# T\n\n## Resumen\n\nTexto.\n\n## Puntos clave\n\n- uno\n- dos\n\n## Fuente\n\n[Leer](https://example.com/a)\n\n## Páginas relacionadas\n\n_ninguna_\n'
        self.assertEqual(i18n.check_es_pair(en,ok),[])
        self.assertTrue(i18n.check_es_pair(en,ok.replace('https://example.com/a','https://example.com/b')))
        self.assertTrue(i18n.check_es_pair(en,ok.replace('- dos\n','')))
        self.assertTrue(i18n.check_es_pair(en,ok.replace('<!-- en-sha: abc123 -->\n','')))
    def test_build_marks_pending_spanish_and_keeps_english_lang(self):
        import build_site as B
        B.LANG='es'
        try:
            self.assertIn('lang="es"',B.shell('t','<p>x</p>','../'))
            self.assertIn('data-l="en"',B.shell('t','<p>x</p>','../'))
        finally: B.LANG='en'
        self.assertIn('lang="en"',B.shell('t','<p>x</p>','../'))

if __name__=='__main__':unittest.main()
