"""Domínio do Bússola com dados de exemplo.

Agrupa, de forma simplificada, o GestorInstancias, o GestorRoteiros, o
MotorProgresso e o ServicoAnalytics da arquitetura do Tópico 3. Nesta fase os
dados ficam em memória; a persistência (PostgreSQL) entra nas fases seguintes.

Semanas 2-3: o roteiro de cada UC passou a ser montado com o padrão Factory
Method (ver atividades.py). As analíticas de progresso (percentagem, atividades
concluídas e em atraso, tópicos concluídos, em dia no tópico atual) são agora
calculadas a partir desses objetos, em vez de valores fixos.
"""
from datetime import date, datetime, timezone
from urllib.parse import quote

from atividades import Atividade, criador_para

# Os 7 parâmetros entregues no Tópico 2 (json_params_url)
PARAMETROS = [
    {"name": "uc_codigo", "type": "text/plain"},
    {"name": "uc_nome", "type": "text/plain"},
    {"name": "roteiro_url", "type": "URL"},
    {"name": "tipologia_avaliacao", "type": "integer"},
    {"name": "data_inicio", "type": "text/plain"},
    {"name": "horas_semanais", "type": "integer"},
    {"name": "lembretes_ativos", "type": "boolean"},
]

# As 12 analíticas entregues no Tópico 2 (analytics_list_url)
CONTRATO_ANALYTICS = {
    "qualAnalytics": [
        {"name": "pagina_progresso", "type": "URL"},
        {"name": "grafico_horas", "type": "URL"},
        {"name": "ultima_reflexao", "type": "text/plain"},
    ],
    "quantAnalytics": [
        {"name": "acedeu_atividade", "type": "boolean"},
        {"name": "percentagem_roteiro", "type": "integer"},
        {"name": "topicos_concluidos", "type": "integer"},
        {"name": "atividades_concluidas", "type": "integer"},
        {"name": "atividades_em_atraso", "type": "integer"},
        {"name": "em_dia_topico_atual", "type": "boolean"},
        {"name": "horas_registadas", "type": "integer"},
        {"name": "dias_sem_atividade", "type": "integer"},
        {"name": "reflexoes_submetidas", "type": "integer"},
    ],
}

# Catálogo de UC (GestorRoteiros, simplificado)
UCS = [
    {"codigo": "22304", "nome": "Arquitetura e Padrões de Software"},
    {"codigo": "22290", "nome": "Investigação Operacional"},
    {"codigo": "IS", "nome": "Integração de Sistemas"},
]

# Roteiro de exemplo por UC, como viria do roteiro_url (GestorRoteiros).
# Cada item tem um "tipo" que escolhe o criador concreto (Factory Method).
ROTEIROS_EXEMPLO = {
    "22304": [
        {"id": "t1-contrato", "tipo": "leitura", "titulo": "Ler o contrato de aprendizagem", "topico": 1, "prazo": "2026-10-18", "horas_previstas": 2},
        {"id": "t1-forum", "tipo": "forum", "titulo": "Reflexão sobre o contrato", "topico": 1, "prazo": "2026-10-25", "horas_previstas": 2, "mensagens_minimas": 1},
        {"id": "t2-demeter", "tipo": "leitura", "titulo": "Artigo sobre a Lei de Demeter", "topico": 2, "prazo": "2026-10-25", "horas_previstas": 4},
        {"id": "t2-proposta", "tipo": "entrega", "titulo": "Proposta de Activity Provider", "topico": 2, "prazo": "2026-11-01", "horas_previstas": 8},
        {"id": "t3-estilos", "tipo": "leitura", "titulo": "Estilos arquitetónicos", "topico": 3, "prazo": "2026-11-08", "horas_previstas": 5},
        {"id": "t3-forum", "tipo": "forum", "titulo": "Debate sobre a arquitetura", "topico": 3, "prazo": "2026-11-15", "horas_previstas": 3, "mensagens_minimas": 2},
        {"id": "t3-arquitetura", "tipo": "entrega", "titulo": "Arquitetura do projeto", "topico": 3, "prazo": "2026-11-15", "horas_previstas": 10},
        {"id": "t4-gof", "tipo": "leitura", "titulo": "Padrões de criação (GoF)", "topico": 4, "prazo": "2026-11-29", "horas_previstas": 5},
        {"id": "t4-quiz", "tipo": "teste", "titulo": "Teste formativo sobre padrões", "topico": 4, "prazo": "2026-12-06", "horas_previstas": 1, "nota_minima": 50},
        {"id": "t4-url", "tipo": "entrega", "titulo": "URL de teste do projeto", "topico": 4, "prazo": "2026-11-22", "horas_previstas": 6},
        {"id": "t4-codigo", "tipo": "entrega", "titulo": "Código e diagramas do padrão", "topico": 4, "prazo": "2026-12-06", "horas_previstas": 9},
        {"id": "t5-estrutura", "tipo": "leitura", "titulo": "Padrões estruturais", "topico": 5, "prazo": "2026-12-20", "horas_previstas": 5},
    ],
}
UC_POR_OMISSAO = "22304"

# Instâncias criadas por deploy (GestorInstancias, em memória)
INSTANCIAS = {}

# Registos de exemplo por estudante (Inven!RAstdID -> id da atividade -> registo)
REGISTOS_EXEMPLO = {
    "1001": {
        "t1-contrato": {"lida": True}, "t1-forum": {"mensagens": 2},
        "t2-demeter": {"lida": True}, "t2-proposta": {"submetida_em": "2026-10-31"},
        "t3-estilos": {"lida": True}, "t3-forum": {"mensagens": 3},
        "t3-arquitetura": {"submetida_em": "2026-11-15"},
        "t4-gof": {"lida": True}, "t4-url": {"submetida_em": "2026-11-22"},
        "t4-quiz": {"nota": 75},
    },
    "1002": {
        "t1-contrato": {"lida": True}, "t1-forum": {"mensagens": 1},
        "t2-demeter": {"lida": True}, "t2-proposta": {"submetida_em": "2026-11-03"},
        "t3-estilos": {"lida": True}, "t3-forum": {"mensagens": 1},
        "t4-quiz": {"nota": 40},
    },
}

# Valores que ainda não dependem do roteiro (registo de horas e reflexões)
EXEMPLOS = {
    "1001": {"acedeu_atividade": True, "horas_registadas": 52, "dias_sem_atividade": 1, "reflexoes_submetidas": 5,
             "ultima_reflexao": "Esta semana organizei melhor as leituras; falta-me tempo para o fórum."},
    "1002": {"acedeu_atividade": True, "horas_registadas": 21, "dias_sem_atividade": 6, "reflexoes_submetidas": 2,
             "ultima_reflexao": "Entrei tarde no semestre e ainda estou a recuperar o Tópico 3."},
}


def listar_ucs():
    return UCS


# ------------------------------------------------------- GestorRoteiros
def montar_roteiro(uc_codigo=UC_POR_OMISSAO):
    """Cria os objetos Atividade do roteiro. Não conhece as classes concretas:
    pede ao criador do tipo de cada item que a construa (Factory Method)."""
    itens = ROTEIROS_EXEMPLO.get(uc_codigo, ROTEIROS_EXEMPLO[UC_POR_OMISSAO])
    return [criador_para(item["tipo"]).construir(item) for item in itens]


# ----------------------------------------------------- GestorInstancias
def criar_instancia(activity_id, uc_codigo=UC_POR_OMISSAO):
    if activity_id not in INSTANCIAS:
        INSTANCIAS[activity_id] = {
            "criada_em": datetime.now(timezone.utc).isoformat(),
            "uc_codigo": uc_codigo,
            "roteiro": montar_roteiro(uc_codigo),
            "estudantes": {},
        }
    return INSTANCIAS[activity_id]


# ------------------------------------------------------- MotorProgresso
def calcular_progresso(roteiro: list[Atividade], registos: dict, hoje: date) -> dict:
    """Usa só a interface Atividade: concluida() e em_atraso()."""
    concluidas = [a for a in roteiro if a.concluida(registos.get(a.id, {}))]
    atrasadas = [a for a in roteiro if a.em_atraso(registos.get(a.id, {}), hoje)]
    topicos = sorted({a.topico for a in roteiro})
    topicos_concluidos = sum(
        all(a.concluida(registos.get(a.id, {})) for a in roteiro if a.topico == t) for t in topicos)
    # tópico atual = o do próximo prazo ainda por chegar (ou o último tópico)
    futuras = sorted((a for a in roteiro if a.prazo >= hoje), key=lambda a: a.prazo)
    topico_atual = futuras[0].topico if futuras else topicos[-1]
    return {
        "percentagem_roteiro": round(100 * len(concluidas) / len(roteiro)) if roteiro else 0,
        "topicos_concluidos": topicos_concluidos,
        "atividades_concluidas": len(concluidas),
        "atividades_em_atraso": len(atrasadas),
        "em_dia_topico_atual": not any(a.topico <= topico_atual for a in atrasadas),
    }


# ------------------------------------------------------ ServicoAnalytics
def obter_analytics(activity_id, base_url, hoje=None):
    """Analíticas de todos os estudantes da instância."""
    hoje = hoje or date.today()
    instancia = criar_instancia(activity_id)
    resultado = []
    for std_id, v in EXEMPLOS.items():
        valores = {**v, **calcular_progresso(instancia["roteiro"], REGISTOS_EXEMPLO.get(std_id, {}), hoje)}
        q = f"activityID={quote(str(activity_id))}&stdID={std_id}"
        resultado.append({
            "inveniraStdID": std_id,
            "quantAnalytics": [
                {"name": a["name"], "value": valores[a["name"]]} for a in CONTRATO_ANALYTICS["quantAnalytics"]
            ],
            "qualAnalytics": [
                {"pagina_progresso": f"{base_url}/qual/pagina_progresso?{q}"},
                {"grafico_horas": f"{base_url}/qual/grafico_horas?{q}"},
                {"ultima_reflexao": v["ultima_reflexao"]},
            ],
        })
    return resultado


def descrever_roteiro(activity_id):
    """Lista as atividades criadas para a instância (para inspeção e testes)."""
    instancia = criar_instancia(activity_id)
    return {"activityID": activity_id, "uc_codigo": instancia["uc_codigo"],
            "atividades": [a.descrever() for a in instancia["roteiro"]]}


def pagina_qualitativa(tipo, activity_id, std_id, hoje=None):
    if tipo not in ("pagina_progresso", "grafico_horas") or std_id not in EXEMPLOS:
        return None
    roteiro = criar_instancia(activity_id)["roteiro"]
    v = {**EXEMPLOS[std_id], **calcular_progresso(roteiro, REGISTOS_EXEMPLO.get(std_id, {}), hoje or date.today())}
    if tipo == "pagina_progresso":
        corpo = (f"<p>Roteiro concluído: <b>{v['percentagem_roteiro']}%</b> · tópicos concluídos: "
                 f"{v['topicos_concluidos']} · atividades concluídas: {v['atividades_concluidas']} · "
                 f"em atraso: {v['atividades_em_atraso']}</p>")
    else:
        horas = [8, 10, 7, 12, 9, 6][: max(1, v["horas_registadas"] // 9)]
        barras = "".join(
            f"<div style='display:flex;align-items:center;margin:3px 0'><span style='width:80px'>Semana {i+1}</span>"
            f"<div style='background:#1f3a68;height:14px;width:{h*20}px'></div><span>&nbsp;{h} h</span></div>"
            for i, h in enumerate(horas))
        corpo = f"<p>Horas registadas por semana (exemplo):</p>{barras}"
    return (f"<!DOCTYPE html><html lang='pt-PT'><meta charset='utf-8'><body style='font-family:Arial;margin:16px'>"
            f"<h3>Bússola · {tipo.replace('_', ' ')}</h3><p><small>Instância {activity_id} · estudante {std_id}"
            f" (dados de exemplo)</small></p>{corpo}</body></html>")
