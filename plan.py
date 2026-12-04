"""Plano A–E e referências de execução (Free Exercise DB)."""

def ex(key, name, sets, target, image, cue, *, kind='reps', rest=75, unilateral=False, load=True):
    return dict(id=key, name=name, sets=sets, target=target, image=image, cue=cue,
                kind=kind, rest=rest, unilateral=unilateral, load=load)

PLAN = {
'A': {'day':'Terça-feira', 'name':'Peitoral, ombros e tríceps', 'focus':'Peitoral superior e deltoide lateral', 'exercises':[
 ex('stick','Mobilidade de ombros com bastão',2,'12','local:stick.svg','Use pegada ampla, braços estendidos e costelas controladas. Eleve o bastão apenas até onde for confortável, sem forçar os ombros.',kind='mobility',rest=30,load=False),
 ex('incline_db','Supino inclinado com halteres',3,'8–12','Incline_Dumbbell_Press','Apoie os pés, mantenha as escápulas estáveis e desça os halteres com controle, sem abrir excessivamente os cotovelos.',rest=150),
 ex('bench','Supino reto com barra',3,'8–12','Barbell_Bench_Press_-_Medium_Grip','Pés firmes, punhos alinhados e barra descendo em direção ao peito. Use travas de segurança ou auxílio de um parceiro.',rest=150),
 ex('pecdeck','Crucifixo na máquina (peck deck)',2,'12–15','Butterfly','Ajuste o assento, preserve leve flexão nos cotovelos e feche os braços sem projetar os ombros.'),
 ex('cable_lat','Elevação lateral na polia',3,'12–15','Standing_Low-Pulley_Deltoid_Raise','Eleve o braço lateralmente até uma altura confortável próxima à dos ombros, sem inclinar o tronco.',unilateral=True),
 ex('supported_row','Remada com apoio peitoral',3,'10–12','Dumbbell_Incline_Row','Apoie o peito no banco inclinado, puxe os cotovelos para trás e evite encolher os ombros.',rest=120),
 ex('rope_push','Tríceps na polia com corda',3,'10–12','Triceps_Pushdown_-_Rope_Attachment','Mantenha os cotovelos próximos ao tronco e estenda os braços sem balançar o corpo.'),
]},
'B': {'day':'Quarta-feira', 'name':'Pernas — quadríceps', 'focus':'Quadríceps, panturrilhas e abdômen', 'exercises':[
 ex('ankle_hip','Mobilidade de tornozelo e quadril',2,'10',['Groiners','Ankle_Circles'],'Faça mobilidade de quadril em afundo confortável e círculos controlados dos tornozelos, sem forçar amplitude.',kind='mobility',rest=30,load=False,unilateral=True),
 ex('hack','Agachamento hack',3,'8–12','Hack_Squat','Mantenha as costas no apoio, pés firmes e joelhos acompanhando a direção dos pés. Desça dentro da amplitude confortável.',rest=150),
 ex('legpress','Leg press 45°',3,'10–12','Leg_Press','Mantenha a pelve apoiada, controle a descida e evite travar os joelhos ou arredondar a lombar.',rest=150),
 ex('legext','Cadeira extensora',2,'12–15','Leg_Extensions','Alinhe o eixo da máquina com o joelho, ajuste o rolo e estenda sem impulso.'),
 ex('seated_curl','Cadeira flexora',3,'10–12','Seated_Leg_Curl','Ajuste o eixo ao joelho e mantenha o quadril apoiado durante toda a flexão.'),
 ex('calf_stand','Panturrilha em pé',3,'12–15','Standing_Calf_Raises','Suba na ponta dos pés e desça lentamente até uma amplitude confortável, sem quicar.'),
 ex('crunch','Abdominal na polia',3,'12–15','Cable_Crunch','Mantenha o quadril estável, aproxime as costelas da pelve e não puxe a corda com os braços.'),
]},
'C': {'day':'Sexta-feira','name':'Costas, bíceps e deltoide posterior','focus':'Largura e espessura das costas', 'exercises':[
 ex('scapula','Mobilidade escapular na barra',2,'12','Scapular_Pull-Up','Com braços estendidos, mova apenas as escápulas, sem dobrar os cotovelos. Use apoio dos pés se necessário.',kind='mobility',rest=30,load=False),
 ex('pulldown','Puxada alta com pegada neutra',3,'10–12','V-Bar_Pulldown','Puxe em direção à parte superior do peito com os cotovelos para baixo; não leve a barra atrás da nuca.',rest=120),
 ex('cable_row','Remada baixa na polia',3,'10–12','Seated_Cable_Rows','Tronco estável, coluna neutra e cotovelos para trás. Evite usar o balanço do corpo.',rest=120),
 ex('one_row','Remada unilateral com halter',3,'10–12','One-Arm_Dumbbell_Row','Apoie-se no banco, mantenha o tronco firme e puxe o halter em direção ao quadril.',rest=120,unilateral=True),
 ex('reverse_fly','Crucifixo inverso na máquina',3,'12–15','Reverse_Machine_Flyes','Apoie o peito, mantenha leve flexão dos cotovelos e abra os braços sem elevar os ombros.'),
 ex('preacher','Rosca Scott',3,'10–12','Preacher_Curl','Apoie os braços, flexione os cotovelos e desça devagar sem forçar a extensão final.'),
 ex('hammer','Rosca martelo',3,'10–12','Hammer_Curls','Palmas voltadas uma para a outra, cotovelos fixos e tronco sem balanço.'),
]},
'D': {'day':'Sábado','name':'Peitoral, ombros e tríceps','focus':'Deltoides e segundo estímulo de peitoral','exercises':[
 ex('shoulder_circles','Mobilidade de ombros',2,'12','Shoulder_Circles','Faça círculos controlados com os braços, aumentando a amplitude gradualmente, sem dor.',kind='mobility',rest=30,load=False),
 ex('db_press','Desenvolvimento com halteres',3,'8–12','Dumbbell_Shoulder_Press','Mantenha os pés firmes, tronco apoiado e evite arquear a lombar ao elevar os halteres.',rest=150),
 ex('machine_press','Supino reto na máquina',3,'10–12','Machine_Bench_Press','Ajuste a altura do banco para que as manoplas fiquem próximas à linha do peito; controle o retorno.',rest=120),
 ex('low_cross','Crossover na polia baixa',3,'12–15','Low_Cable_Crossover','Parta das polias baixas, cotovelos levemente flexionados e aproxime as mãos à frente, sem impulso.'),
 ex('db_lat','Elevação lateral com halteres',3,'12–15','Side_Lateral_Raise','Eleve os braços lateralmente sem encolher os ombros, mantendo os cotovelos ligeiramente flexionados.'),
 ex('cable_lat','Elevação lateral unilateral na polia',2,'12–15','Standing_Low-Pulley_Deltoid_Raise','Controle a subida e a descida; evite inclinar ou rodar o tronco.',unilateral=True),
 ex('overhead_tri','Tríceps francês na polia',3,'10–12','Cable_Rope_Overhead_Triceps_Extension','Mantenha os cotovelos próximos e o abdômen firme enquanto estende os braços acima da cabeça.'),
]},
'E': {'day':'Domingo','name':'Pernas — posteriores e glúteos','focus':'Cadeia posterior e estabilidade unilateral','exercises':[
 ex('hip_mob','Mobilidade de quadril',2,'10','Standing_Hip_Circles','Faça círculos de quadril controlados, mantendo a postura e sem forçar amplitude.',kind='mobility',rest=30,load=False),
 ex('rdl','Levantamento terra romeno',3,'8–12','Romanian_Deadlift','Joelhos levemente flexionados, quadril para trás e barra próxima das pernas. Pare antes de perder a posição neutra da coluna.',rest=150),
 ex('hipthrust','Elevação pélvica com carga',3,'10–12','Barbell_Hip_Thrust','Apoie a parte superior das costas no banco estável e eleve o quadril sem hiperestender a lombar.',rest=120),
 ex('bulgarian','Agachamento búlgaro',3,'10–12','Split_Squat_with_Dumbbells','Apoie o pé de trás, mantenha o pé da frente firme e desça com controle. Faça ambos os lados.',rest=120,unilateral=True),
 ex('lying_curl','Mesa flexora',3,'10–12','Lying_Leg_Curls','Alinhe o joelho ao eixo da máquina, mantenha a pelve no apoio e flexione sem levantar o quadril.'),
 ex('abductor','Cadeira abdutora',2,'12–15','Thigh_Abductor','Apoie o tronco e abra as pernas com controle, sem usar impulso.'),
 ex('calf_seated','Panturrilha sentada',3,'12–15','Seated_Calf_Raise','Mantenha o apoio sobre as coxas e mova os calcanhares com amplitude confortável e controle.'),
 ex('plank','Prancha abdominal',3,'30–60 s','Plank','Cotovelos sob os ombros, corpo alinhado e abdômen firme; respire normalmente.',kind='seconds',load=False),
]}}
# Cardio preservado como complemento opcional, fora das séries de musculação.
CARDIO = ex('cardio','Cardio opcional — bicicleta ergométrica',1,'15–25 min','local:bike.svg','Pedale em intensidade moderada, mantendo o selim ajustado e postura confortável.',kind='minutes',rest=0,load=False)
ORDER = list(PLAN)
