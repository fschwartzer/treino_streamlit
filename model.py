"""Estado e regras de negócio, sem dependência de Streamlit."""
import copy
from datetime import datetime
from zoneinfo import ZoneInfo
from uuid import uuid4
from math import isfinite
from plan import PLAN, ORDER, CARDIO


def now():
    return datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat(timespec='seconds')


def blank():
    return {'version':1,'next':'A','active':None,'history':[]}


def exercises(letter):
    return PLAN[letter]['exercises'] + ([CARDIO] if letter in 'ACD' else [])


def new_workout(letter):
    assert letter in PLAN
    return {'uid':uuid4().hex,'letter':letter,'started':now(),'items':{}}


def empty_item(ex):
    return {'done':False,'sets':[{'kg':None,'value':None} for _ in range(ex['sets'])],'note':''}


def item(workout, ex):
    return workout['items'].get(ex['id'],empty_item(ex))


def progress(workout):
    required=PLAN[workout['letter']]['exercises']
    return sum(item(workout,e)['done'] for e in required),len(required)


def next_letter(letter):
    return ORDER[(ORDER.index(letter)+1)%len(ORDER)]


def finish(data, allow_partial=False):
    data=copy.deepcopy(data)
    w=data['active']
    if not w: raise ValueError('Nenhum treino em andamento.')
    done,total=progress(w)
    if not allow_partial and done != total: raise ValueError('Ainda há exercícios pendentes.')
    if done == 0: raise ValueError('Marque ao menos um exercício antes de finalizar.')
    w['finished']=now(); w['complete']=done==total
    data['history'].append(w); data['next']=next_letter(w['letter']); data['active']=None
    return data


def previous(data, exercise_id, letter=None):
    # Prioriza a mesma ficha; evita confundir dois volumes/ordens diferentes.
    for w in reversed(data['history']):
        if letter is not None and w['letter']!=letter: continue
        entry=w['items'].get(exercise_id)
        if entry and entry['done'] and any(s['value'] is not None or s['kg'] is not None for s in entry['sets']):
            return entry,w['finished']
    return None,None


def validate(raw):
    """Valida e normaliza backups. Não confia em dados do navegador."""
    if not isinstance(raw,dict) or raw.get('version')!=1 or raw.get('next') not in PLAN or not isinstance(raw.get('history'),list):
        raise ValueError('Formato de backup incompatível.')
    def date(s):
        if not isinstance(s,str) or len(s)>50: raise ValueError('Data inválida.')
        d=datetime.fromisoformat(s)
        if d.tzinfo is None: raise ValueError('Data sem fuso horário.')
        return s
    def numeric(v,maximum,integer=False):
        if v is None: return None
        if type(v) not in (int,float) or not isfinite(v) or not 0<=v<=maximum or (integer and v!=int(v)):
            raise ValueError('Carga, repetições ou duração inválidas.')
        return int(v) if integer else float(v)
    def workout(w,history=False):
        if not isinstance(w,dict) or w.get('letter') not in PLAN or not isinstance(w.get('items'),dict): raise ValueError('Ficha inválida.')
        uid=w.get('uid')
        if not isinstance(uid,str) or not 1<=len(uid)<=80 or not uid.isalnum(): raise ValueError('Identificador inválido.')
        out={'uid':uid,'letter':w['letter'],'started':date(w['started']),'items':{}}
        for e in exercises(w['letter']):
            x=w['items'].get(e['id'])
            if x is None: continue
            if not isinstance(x,dict) or type(x.get('done')) is not bool or not isinstance(x.get('sets'),list) or len(x['sets'])!=e['sets']:
                raise ValueError('Séries incompatíveis com o plano.')
            note=x.get('note','')
            if not isinstance(note,str) or len(note)>1000: raise ValueError('Observação inválida.')
            ss=[]
            for s in x['sets']:
                if not isinstance(s,dict): raise ValueError('Série inválida.')
                ss.append({'kg':numeric(s.get('kg'),2000) if e['load'] else None,'value':numeric(s.get('value'),3600,True)})
            out['items'][e['id']]={'done':x['done'],'sets':ss,'note':note}
        if history:
            out['finished']=date(w['finished']); d,t=progress(out); out['complete']=d==t
        return out
    active=raw.get('active')
    return {'version':1,'next':raw['next'],'active':workout(active) if active is not None else None,'history':[workout(w,True) for w in raw['history']]}
