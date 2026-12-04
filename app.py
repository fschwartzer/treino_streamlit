from pathlib import Path
from urllib.parse import quote
from uuid import uuid4
from datetime import datetime
import copy
import csv
import io
import json
import time
import streamlit as st
import streamlit.components.v1 as components
from plan import PLAN, ORDER
from model import blank, new_workout, item, progress, finish, previous, validate, exercises, next_letter, series_progress, set_series, next_exercise

ROOT=Path(__file__).resolve().parent
BASE='https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/exercises/'
st.set_page_config(page_title='Meu Treino | A–E',page_icon='💪',layout='centered')
st.markdown('''<style>
.block-container {max-width:760px;padding-top:1.5rem;padding-bottom:4rem}
[data-testid="stButton"] button,[data-testid="stFormSubmitButton"] button {min-height:44px}
[data-testid="stMetricValue"] {font-size:1.55rem}
[data-testid="stExpander"] summary {min-height:48px}
@media(max-width:600px){.block-container{padding-left:1rem;padding-right:1rem}.stTabs [data-baseweb="tab"]{padding-left:9px;padding-right:9px}}
</style>''',unsafe_allow_html=True)

bridge=components.declare_component('treino_browser_store',path=str(ROOT/'browser_store'))
rest_timer=components.declare_component('treino_rest_timer',path=str(ROOT/'rest_timer'))
ss=st.session_state
response=bridge(pending=ss.get('pending'),key='treino_store',default=None)
if 'data' not in ss:
    if response is None:
        st.caption('Carregando o registro local do treino…')
        if st.button('Continuar sem armazenamento local (somente esta sessão)'):
            ss.data=blank(); ss.storage_error=True; st.rerun()
        st.stop()
    try:
        ss.data=validate(response['data']) if response.get('data') is not None else blank()
        ss.storage_error=response.get('status')!='ok'
    except (ValueError,TypeError,KeyError):
        ss.data=blank(); ss.storage_error=True
        ss.load_error=True
if response and response.get('status')=='error': ss.storage_error=True
if response and response.get('status')=='ok' and ss.get('pending') and response.get('token')==ss.pending['token']:
    ss.pending=None; ss.storage_error=False

def save(data):
    ss.data=data
    ss.pending={'token':uuid4().hex,'data':data}
    st.rerun()


def date_label(s):
    return datetime.fromisoformat(s).strftime('%d/%m/%Y · %H:%M')


def image_pair(e):
    refs=e['image'] if isinstance(e['image'],list) else [e['image']]
    for ref in refs:
        if ref.startswith('local:'):
            st.image(str(ROOT/'assets'/ref[6:]),use_container_width=True)
            st.caption('Esquema ilustrativo próprio; confira a amplitude com o instrutor.')
            continue
        cols=st.columns(2)
        for i,col in enumerate(cols):
            local=ROOT/'assets'/'photos'/ref/f'{i}.jpg'
            url=BASE+quote(ref,safe='')+f'/{i}.jpg'
            with col:
                st.image(str(local) if local.exists() else url,use_container_width=True)
                st.caption(f'Posição {i+1}')
        st.caption('Referência visual: Free Exercise DB. A ordem das fotos pode variar conforme o exercício e o aparelho.')
        st.markdown(f'[Abrir fotos de referência]({BASE+quote(ref,safe="")+"/0.jpg"})')


def prescription(e):
    return f"{e['sets']} × {e['target']}"+(' por lado' if e['unilateral'] else '')


def unit(e):
    return {'seconds':'Segundos','minutes':'Minutos'}.get(e['kind'],'Repetições')


def last_entry(data,e,letter):
    old,when=previous(data,e['id'],letter)
    if old:
        chunks=[]
        for i,s in enumerate(old['sets']):
            if s['kg'] is not None or s['value'] is not None:
                kg=f"{s['kg']:g} kg × " if s['kg'] is not None else ''
                value='—' if s['value'] is None else f"{s['value']}"
                chunks.append(f"{i+1}: {kg}{value}")
        st.caption(f"Última execução nesta ficha · {date_label(when)} · {' | '.join(chunks)}")
    return old


def render_exercise(data,w,e,num):
    entry=item(w,e)
    prefix=f"{w['uid']}_{e['id']}"
    st.subheader(f"{num:02d}. {e['name']}")
    st.caption(prescription(e)+(' · opcional' if e['kind']=='minutes' else '')+f" · {e['rest']} s de descanso")
    count=sum(x['done'] for x in entry['sets'])
    st.caption(f'{count}/{e["sets"]} séries concluídas. Toque novamente para desmarcar.')
    cols=st.columns(e['sets'])
    for i,(col,series) in enumerate(zip(cols,entry['sets'])):
        label=f"{'✓' if series['done'] else '○'} Série {i+1}"
        if col.button(label,key=f'{prefix}_set_{i}',type='primary' if series['done'] else 'secondary',use_container_width=True):
            completing=not series['done']
            d=set_series(data,e,i,completing)
            if completing:
                if e['rest']:
                    ss.rest_event={'token':uuid4().hex,'workout':w['uid'],'exercise':e['id'],'label':e['name'],'duration':e['rest'],'end':int(time.time()*1000)+e['rest']*1000}
                if item(d['active'],e)['done']:
                    following=next_exercise(d['active'],e['id'])
                    if following is not None: ss.advance_to=following
            save(d)
    if entry['done']: st.success('Exercício concluído.')
    with st.expander('Imagens e execução'):
        image_pair(e); st.write(e['cue'])
    with st.expander('Registrar cargas e repetições (opcional)'):
        last_entry(data,e,w['letter'])
        if e['load']: st.caption('Use sempre a mesma convenção de carga (por halter, total da barra ou máquina).')
        with st.form(prefix+'_form'):
            values=[]
            for i,series in enumerate(entry['sets']):
                st.markdown(f'**Série {i+1}**')
                if e['load']:
                    c1,c2=st.columns(2)
                    kg=c1.number_input('Carga (kg)',min_value=0.0,max_value=2000.0,value=series['kg'],step=0.5,format='%.1f',key=f'{prefix}_{i}_kg')
                    val=c2.number_input(unit(e),min_value=0,max_value=3600,value=series['value'],step=1,key=f'{prefix}_{i}_value')
                else:
                    kg=None
                    val=st.number_input(unit(e),min_value=0,max_value=3600,value=series['value'],step=1,key=f'{prefix}_{i}_value')
                values.append({'kg':kg,'value':val,'done':series['done']})
            note=st.text_input('Observação (opcional)',value=entry['note'],max_chars=1000,key=prefix+'_note')
            if st.form_submit_button('Salvar registros',use_container_width=True):
                d=copy.deepcopy(data);d['active']['items'][e['id']]={'done':entry['done'],'sets':values,'note':note};save(d)


def csv_data(data):
    out=io.StringIO(); wr=csv.writer(out,delimiter=';')
    wr.writerow(['data','ficha','exercicio','exercicio_concluido','serie','serie_concluida','carga_kg','repeticoes','segundos','minutos','observacao','treino_completo'])
    for w in data['history']:
        for e in exercises(w['letter']):
            x=w['items'].get(e['id'])
            if not x: continue
            for i,s in enumerate(x['sets']):
                v=s['value']; k=e['kind']; note=x['note']
                # Proteção contra interpretação de fórmulas em planilhas.
                if note.lstrip().startswith(('=','+','-','@')): note="'"+note
                wr.writerow([w['finished'],w['letter'],e['name'],x['done'],i+1,s['done'],s['kg'],v if k in ('reps','mobility') else None,v if k=='seconds' else None,v if k=='minutes' else None,note,w['complete']])
    return '\ufeff'+out.getvalue()


data=ss.data
st.title('Meu Treino')
st.caption('Hipertrofia · 5 fichas · acompanhamento pessoal')
if ss.get('storage_error'):
    st.warning('O navegador não confirmou o armazenamento local. Use o backup JSON para evitar perda de dados.')
elif ss.get('pending'):
    st.caption('Salvando alterações no navegador…')
else:
    st.caption('Dados locais no navegador · sem conta')
if ss.get('load_error'): st.warning('O registro anterior não pôde ser lido. Restaure um backup, se disponível.')

tab1,tab2,tab3,tab4=st.tabs(['Treino','Fichas','Histórico','Backup'])
with tab1:
    w=data['active']
    if not w:
        letter=data['next']; p=PLAN[letter]
        st.caption('PRÓXIMA FICHA · sequência A → B → C → D → E')
        st.header(f'{letter} — {p["name"]}')
        st.write(p['focus']); st.caption(f"Dia de referência: {p['day']} · {len(p['exercises'])} exercícios")
        if st.button(f'Iniciar ficha {letter}',type='primary',use_container_width=True):
            d=copy.deepcopy(data); d['active']=new_workout(letter); save(d)
        with st.expander('Escolher outra ficha'):
            chosen=st.selectbox('Ficha',ORDER,index=ORDER.index(letter),format_func=lambda k:f'{k} — {PLAN[k]["name"]}',key='other_'+letter)
            if st.button('Iniciar ficha selecionada',use_container_width=True,key='start_other'):
                d=copy.deepcopy(data); d['active']=new_workout(chosen); save(d)
            st.caption('A sequência será retomada após a ficha escolhida quando você finalizar o treino.')
        if data['history']:
            st.caption(f"Último treino: ficha {data['history'][-1]['letter']} · {date_label(data['history'][-1]['finished'])}")
    else:
        p=PLAN[w['letter']]; done,total=progress(w)
        st.caption('TREINO EM ANDAMENTO')
        st.header(f"{w['letter']} — {p['name']}")
        st.progress(done/total,text=f'{done}/{total} exercícios concluídos · {round(100*done/total)}%')
        st.caption(f"Iniciado em {date_label(w['started'])} · próxima ficha após finalizar: {next_letter(w['letter'])}")
        sd,stotal=series_progress(w)
        st.caption(f'{sd}/{stotal} séries obrigatórias concluídas')
        es=exercises(w['letter']); ids=[e['id'] for e in es]; by_id={e['id']:e for e in es}
        selection_key=w['uid']+'_exercise_selection'
        advance=ss.pop('advance_to',None)
        if advance in ids: ss[selection_key]=advance
        if ss.get(selection_key) not in ids: ss[selection_key]=next_exercise(w) or ids[-1]
        def exercise_label(k):
            e=by_id[k]; n=sum(x['done'] for x in item(w,e)['sets'])
            return f"{'✓' if item(w,e)['done'] else '○'} {ids.index(k)+1:02d}. {e['name']} ({n}/{e['sets']})"
        selected=st.selectbox('Exercício atual · toque para trocar',ids,format_func=exercise_label,key=selection_key)
        e=by_id[selected]
        rest_timer(workout=w['uid'],exercise=e['id'],label=e['name'],seconds=e['rest'] or 75,trigger=ss.get('rest_event'),key=w['uid']+'_global_timer',default=None)
        render_exercise(data,w,e,ids.index(selected)+1)
        cprev,cnext=st.columns(2)
        if cprev.button('← Anterior',disabled=ids.index(selected)==0,use_container_width=True,key=w['uid']+'_prev'):
            ss.advance_to=ids[ids.index(selected)-1];st.rerun()
        if cnext.button('Próximo →',disabled=ids.index(selected)==len(ids)-1,use_container_width=True,key=w['uid']+'_next'):
            ss.advance_to=ids[ids.index(selected)+1];st.rerun()
        st.divider()
        if done==total:
            if st.button('Finalizar treino e avançar ficha',type='primary',use_container_width=True): save(finish(data))
        else:
            st.info(f'Faltam {total-done} exercícios obrigatórios. O cardio é opcional e não impede a conclusão.')
            with st.expander('Finalizar treino parcial ou descartar'):
                if any(s['done'] for x in w['items'].values() for s in x['sets']):
                    confirmed=st.checkbox('Confirmo que quero encerrar com exercícios pendentes.',key=w['uid']+'_partial')
                    if st.button('Finalizar parcial e avançar ficha',disabled=not confirmed,use_container_width=True): save(finish(data,True))
                discard=st.checkbox('Confirmo que quero descartar este treino sem salvar no histórico.',key=w['uid']+'_discard')
                if st.button('Descartar treino',disabled=not discard,use_container_width=True):
                    d=copy.deepcopy(data);d['active']=None;save(d)
        if done==total:
            with st.expander('Descartar sem gravar'):
                discard=st.checkbox('Confirmo o descarte.',key=w['uid']+'_discard_complete')
                if st.button('Descartar',disabled=not discard,use_container_width=True):
                    d=copy.deepcopy(data);d['active']=None;save(d)
with tab2:
    st.subheader('Programa de 8 semanas')
    st.caption('Segunda e quinta: descanso. A ordem é sequencial; se faltar um dia, a próxima ficha permanece disponível.')
    chosen=st.selectbox('Consultar ficha',ORDER,format_func=lambda k:f'{k} · {PLAN[k]["day"]}',key='browse')
    p=PLAN[chosen];st.header(p['name']);st.caption(p['focus'])
    for i,e in enumerate(exercises(chosen),1):
        with st.expander(f"{i:02d}. {e['name']} · {prescription(e)}"):
            image_pair(e);st.write(e['cue']);st.caption(f"Descanso: {e['rest']} s" if e['rest'] else 'Opcional')
    st.info('Dupla progressão: quando atingir o máximo de repetições em todas as séries com boa técnica e 1–3 repetições em reserva, aumente a carga no menor incremento disponível.')
with tab3:
    st.subheader('Seu histórico')
    hist=data['history']; a,b=st.columns(2)
    a.metric('Treinos registrados',len(hist)); b.metric('Treinos completos',sum(w['complete'] for w in hist))
    if not hist: st.caption('Finalize um treino para começar seu histórico.')
    else:
        filter_letter=st.selectbox('Filtrar por ficha',['Todas']+ORDER,key='filter_history')
        for w in reversed(hist):
            if filter_letter!='Todas' and w['letter']!=filter_letter: continue
            done,total=progress(w)
            with st.expander(f"{date_label(w['finished'])} · {w['letter']} · {done}/{total} · {'completo' if w['complete'] else 'parcial'}"):
                for e in exercises(w['letter']):
                    x=w['items'].get(e['id'])
                    if not x: continue
                    st.markdown(('✓ ' if x['done'] else '○ ')+e['name'])
                    for i,s in enumerate(x['sets']):
                        if not s['done'] and s['kg'] is None and s['value'] is None: continue
                        kg=f"{s['kg']:g} kg · " if s['kg'] is not None else ''
                        value='—' if s['value'] is None else str(s['value'])
                        st.caption(f"{'✓' if s['done'] else '○'} Série {i+1}: {kg}{value} {unit(e).lower()}")
                    if x['note']: st.text(x['note'])
        st.download_button('Exportar histórico CSV',csv_data(data),'historico_treino.csv','text/csv',use_container_width=True)
with tab4:
    st.subheader('Backup e privacidade')
    st.write('O histórico fica no armazenamento local deste navegador. Não depende de arquivos do servidor e não é sincronizado entre celular e computador. Limpar os dados do site, usar modo anônimo ou mudar o endereço do aplicativo pode apagar ou separar os registros.')
    st.download_button('Baixar backup completo (JSON)',json.dumps(data,ensure_ascii=False,indent=2),'backup_treino.json','application/json',use_container_width=True)
    file=st.file_uploader('Restaurar backup JSON',type=['json'])
    if file:
        try:
            if file.size>8_000_000: raise ValueError('Arquivo muito grande.')
            candidate=validate(json.loads(file.getvalue()));st.caption(f"Backup: {len(candidate['history'])} treinos · próxima ficha {candidate['next']}")
            confirm=st.checkbox('Confirmo que a restauração substituirá todo o histórico e treino atual.')
            if st.button('Restaurar backup',disabled=not confirm,use_container_width=True): save(candidate)
        except (ValueError,KeyError,TypeError,OverflowError) as err: st.error(f'Backup inválido: {err}')
    with st.expander('Apagar todos os dados'):
        reset=st.checkbox('Confirmo que quero apagar histórico e progresso.',key='reset_confirm')
        if st.button('Apagar tudo',disabled=not reset,use_container_width=True): save(blank())
    st.divider()
    st.caption('Fotos: [Free Exercise DB](https://github.com/yuhonas/free-exercise-db) (dataset declarado de domínio público). Esquemas de bastão e bicicleta: próprios. As referências são educativas e não substituem a orientação presencial. Interrompa movimentos que provoquem dor aguda.')
