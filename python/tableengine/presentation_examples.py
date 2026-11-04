"""Installed public authoring examples; optional renderers consume saved documents."""
from pathlib import Path
import argparse
import tableengine as ti
from .gallery_examples import run as gallery

def run(output):
    out=Path(output)
    out.mkdir(parents=True,exist_ok=False)
    gallery(out/'gallery')
    titles={'hierarchy':'Regional scenario exploration','pivot':'Scenario matrix','scientific':'Scientific comparison','agent-saved':'Human and agent continuation'}
    for name,title in titles.items():
        document=ti.load_document(out/'gallery'/f'{name}.json')
        for theme in ['light','dark']:
            styled=ti.style_table(
                document,
                expected_revision=document['revision'],
                operation_id=f'presentation-{theme}',
                theme=theme,
                title=title,
                subtitle='Supplied values and scientific context; no aggregation performed',
                density='comfortable',
                accent='teal',
            )
            assert styled['sources']==document['sources']
            ti.save_document(styled,out/f'{name}-{theme}.json')
            assert ti.load_document(out/f'{name}-{theme}.json')==styled
    return out

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True)
    run(parser.parse_args().output)
