"""Comprobaciones de publicación: borradores, metadatos y rutas reales."""
import copy
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location('articles', Path(__file__).with_name('build_articles.py'))
builder = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(builder)


class PublishingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for folder in ['content', 'css', 'js', 'assets']:
            shutil.copytree(builder.ROOT / folder, self.root / folder)
        for name in ['index.html', 'sitemap.xml']:
            shutil.copy2(builder.ROOT / name, self.root / name)
        self.patch = patch.object(builder, 'ROOT', self.root)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.tmp.cleanup()

    def publish(self):
        path = self.root / 'content/articles/ejecucion-reforma-integral-mallorca.json'
        a = json.loads(path.read_text())
        a.update(status='published', reviewed=True, datePublished='2026-12-15', dateModified='2026-12-15')
        path.write_text(json.dumps(a))
        return path, a

    def test_drafts_do_not_leak_into_production_or_sitemap(self):
        result = builder.build()
        self.assertEqual(result['articles'], 0)
        self.assertIn('noindex, follow', (self.root / 'articulos/index.html').read_text())
        self.assertNotIn('/articulos/', (self.root / 'sitemap.xml').read_text())
        self.assertEqual(len(list((self.root / 'articulos').rglob('index.html'))), 1)

    def test_published_article_has_consistent_schema_and_real_service_contact_links(self):
        path, a = self.publish()
        builder.build()
        text = (self.root / 'articulos' / a['slug'] / 'index.html').read_text()
        self.assertIn('BlogPosting', text)
        self.assertIn('og:image', text)
        self.assertIn('coordinacion-gremios-1080.webp', text)
        self.assertIn('href="/#reformas-integrales"', text)
        self.assertIn('href="/#contacto"', text)
        self.assertNotIn('noindex', text)
        self.assertNotIn('Borrador editorial', text)
        self.assertIn(builder.ORIGIN + builder.href(a), (self.root / 'sitemap.xml').read_text())

    def test_publishing_requires_review(self):
        path, a = self.publish()
        a['reviewed'] = False
        path.write_text(json.dumps(a))
        with self.assertRaises(ValueError):
            builder.build()

    def test_images_are_responsive_and_missing_local_assets_block_publication(self):
        articles = builder.load_articles()
        a = next(a for a in articles if a['service'] == 'locales')
        text = builder.detail_page(a, articles, True)
        self.assertIn('srcset=', text)
        self.assertIn('loading="lazy"', text)
        self.assertIn('fetchpriority="high"', text)
        self.assertIn('editorial-galeria', text)
        asset = self.root / a['image']['variants'][0]['src'].lstrip('/')
        asset.unlink()
        with self.assertRaises(ValueError):
            builder.load_articles()

    def test_unsafe_source_links_and_duplicate_anchors_are_rejected(self):
        a = copy.deepcopy(builder.load_articles()[0])
        with self.assertRaises(ValueError):
            builder.safe_url('javascript:alert(1)')
        path = self.root / 'content/articles' / (a['slug'] + '.json')
        a['sections'][1]['id'] = a['sections'][0]['id']
        path.write_text(json.dumps(a))
        with self.assertRaises(ValueError):
            builder.load_articles()

    def test_preview_includes_drafts_without_published_schema_and_without_touching_sitemap(self):
        before = (self.root / 'sitemap.xml').read_bytes()
        result = builder.build(preview=True)
        self.assertEqual(result['articles'], 2)
        pages = list((self.root / 'preview/articulos').rglob('index.html'))
        self.assertEqual(len(pages), 3)
        for page in pages:
            text = page.read_text()
            self.assertIn('noindex, follow', text)
            self.assertNotIn('BlogPosting', text)
        self.assertEqual(before, (self.root / 'sitemap.xml').read_bytes())


if __name__ == '__main__':
    unittest.main()
