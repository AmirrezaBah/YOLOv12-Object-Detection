import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / 'dataset/reconstructed/prepare.py'
spec = importlib.util.spec_from_file_location('prepare', SCRIPT)
p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)

class PreparationTests(unittest.TestCase):
    def test_stratification(self):
        labels = [{0,1} if i%7==0 else {i%9} if i%11 else set() for i in range(100)]
        a = p.stratify_indices(labels,42)
        self.assertEqual([a.count(i) for i in range(3)],[80,10,10])
        self.assertEqual(a,p.stratify_indices(labels,42))
        self.assertTrue(all(i in a for i in range(3)))

    def test_hash_thresholds(self):
        a=('train','images/train/a.jpg',0); b=('valid','images/valid/b.jpg',31); c=('test','images/test/c.jpg',63); d=('train','images/train/d.jpg',0)
        self.assertIn((a[1],b[1],5),list(p.hash_matches([a,b,c,d],[],5,True)))
        self.assertNotIn((a[1],c[1],6),list(p.hash_matches([a,b,c,d],[],5,True)))
        self.assertNotIn((a[1],d[1],0),list(p.hash_matches([a,b,c,d],[],5,True)))
        self.assertEqual(list(p.hash_matches([a],[('test','x',255),('test','y',511)],8)),[(a[1],'x',8)])

    def test_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); source=root/'source'; (source/'images').mkdir(parents=True); (source/'labels').mkdir()
            for i in range(20):
                Image.new('RGB',(16,16),(i*10,100,50)).save(source/'images'/f'{i}.png')
                (source/'labels'/f'{i}.txt').write_text('0 0.5 0.5 0.4 0.4\n')
            def run(*args): return subprocess.run([sys.executable,str(SCRIPT),*map(str,args)],check=True,capture_output=True,text=True)
            run('sample','--images',source/'images','--labels',source/'labels','--count',10,'--output',root/'sample')
            self.assertEqual(len(p.pairs(root/'sample/images',root/'sample/labels')),10)
            manifest=root/'manifest.json';manifest.write_text(json.dumps({'sources':[{'prefix':'test','images':'source/images','labels':'source/labels','mapping':{'0':6}}]}))
            run('merge','--manifest',manifest,'--output',root/'merged')
            self.assertTrue((root/'merged/labels/test_0.txt').read_text().startswith('6 '))
            run('split','--input',root/'merged','--output',root/'split')
            counts=[len(p.pairs(root/'split/images'/s,root/'split/labels'/s)) for s in p.SPLITS];self.assertEqual(counts,[16,2,2])
            (root/'mapping.json').write_text('{"6": 1}')
            run('remap','--input',root/'split','--mapping',root/'mapping.json','--output',root/'remapped','--resize',32)
            self.assertEqual([len(p.pairs(root/'remapped/images'/s,root/'remapped/labels'/s)) for s in p.SPLITS],counts)
            self.assertTrue(next((root/'remapped/labels/train').glob('*.txt')).read_text().startswith('1 '))
            run('screen','--internal',root/'split','--output',root/'screen')
            self.assertGreater(len((root/'screen/candidate_pairs.csv').read_text().splitlines()),1)
            excluded=next((root/'split/images/test').glob('*.png')); (root/'exclude.txt').write_text(excluded.relative_to(root/'split').as_posix())
            run('apply-exclusions','--input',root/'split','--exclude',root/'exclude.txt','--output',root/'cleaned')
            self.assertTrue(excluded.exists());self.assertEqual(len(p.pairs(root/'cleaned/images/test',root/'cleaned/labels/test')),1)
            self.assertEqual(json.loads(run('stats','--input',root/'cleaned').stdout)[2]['images'],1)
            self.assertEqual(p.phash(excluded),p.phash(excluded))
            run('screen','--internal',root/'split','--external',root/'cleaned','--output',root/'external_screen')
            self.assertGreater(len((root/'external_screen/candidate_pairs.csv').read_text().splitlines()),1)

if __name__=='__main__': unittest.main()
