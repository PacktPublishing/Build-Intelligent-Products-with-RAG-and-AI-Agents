"""Offline Streamlit checks: admission, session isolation, and output reruns."""
import io
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from streamlit.testing.v1 import AppTest
from roast import ResumeCheck, Critique

APP=Path(__file__).resolve().parent.parent/'app.py'
TEXT="EXPERIENCE\nManaged social media accounts\n"+"Synthetic career history. "*20

def parse(**kwargs):
    obj=ResumeCheck(is_resume=True) if kwargs['text_format'] is ResumeCheck else Critique(score=7,critique='`Managed social media accounts` needs a concrete result.',evidence=['Managed social media accounts'])
    return SimpleNamespace(status='completed',output_parsed=obj,usage=None)
fake=SimpleNamespace(responses=SimpleNamespace(parse=parse))
with patch('roast.create_client',return_value=fake), patch('ingest.extract_resume_text',return_value=TEXT), patch('streamlit.file_uploader',return_value=io.BytesIO(b'synthetic fixture')):
    a=AppTest.from_file(str(APP));a.secrets['OPENAI_API_KEY']='offline-test';a.secrets['DEMO_ACCESS_CODE']='test-code'
    a.run(timeout=10);assert not a.exception
    a.text_input[0].set_value('wrong');a.checkbox[0].check();a.button[0].click().run();assert a.error
    a.text_input[0].set_value('test-code');a.button[0].click().run();assert not a.exception
    a.text_input[0].set_value('Marketing Manager');a.button[0].click().run();assert not a.exception
    assert a.session_state['latest_result'].startswith('SCORE: 7/10')
    a.run();assert not a.exception and len(a.session_state['history'])==1
    assert any('concrete result' in x.value for x in a.markdown)
    b=AppTest.from_file(str(APP));b.secrets['OPENAI_API_KEY']='offline-test';b.secrets['DEMO_ACCESS_CODE']='test-code';b.run()
    assert 'email' not in [x.label.lower() for x in b.text_input]
    b.text_input[0].set_value('test-code');b.checkbox[0].check();b.button[0].click().run()
    assert b.session_state['history']==[] and a.session_state['session_id']!=b.session_state['session_id']
print('PASS: wrong-code refusal, valid admission, full-result rerun persistence, and separate session history. No live API calls.')
