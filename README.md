# Bússola – Roteiro de UC (Activity Provider para a Inven!RA)

Projeto da UC Arquitetura e Padrões de Software (UAb, 2026/27). Tópico 4: servidor RESTful que responde aos cinco pedidos da Inven!RA (semana 1) aplica o padrão de criação Factory Method às atividades do roteiro (Tópico 4) e organiza o roteiro como uma árvore com o padrão de estrutura Composite (Tópico 5). O serviço "Provide activity" fica para uma fase seguinte.

Tecnologia: Python 3, Flask e Gunicorn, alojado no Render.

## Serviços

| Serviço Inven!RA | Método e caminho | Resposta |
|---|---|---|
| Registo da atividade | `GET /` | JSON com os cinco URL |
| config_url | `GET /configuracao` | Página HTML com os campos de configuração (sem botão de guardar) |
| json_params_url | `GET /json-params` | Lista JSON dos 7 parâmetros |
| user_url (deploy) | `GET /deploy?activityID=<id>` | URL de acesso à instância (texto) |
| analytics_list_url | `GET /analytics-list` | JSON com `qualAnalytics` e `quantAnalytics` |
| analytics_url | `POST /analytics` com `{"activityID": "<id>"}` | Analíticas por estudante; cada indicador (quantitativo ou qualitativo) traz `name`, `type` e `value`, com o `type` publicado em `/analytics-list` |

Serviço auxiliar, fora do contrato da Inven!RA: `GET /roteiro?activityID=<id>` devolve a árvore do roteiro (UC → tópicos → atividades), com a classe concreta de cada atividade. Com `&stdID=1001` (ou `1002`) inclui o progresso desse estudante em cada nó.

As analíticas qualitativas do tipo URL apontam para `GET /qual/pagina_progresso` e `GET /qual/grafico_horas`.

## Padrão de criação: Factory Method

O roteiro de uma UC é uma lista de itens com um campo `tipo` (`leitura`, `teste`, `forum`, `entrega`). Cada tipo tem uma regra de conclusão própria. O `GestorRoteiros` (`dominio.montar_roteiro`) pede ao criador do tipo que construa a atividade e nunca instancia as classes concretas. O `MotorProgresso` (`dominio.calcular_progresso`) só usa a interface `Atividade` (`concluida`, `em_atraso`).

| Papel no GoF | Classe (em `atividades.py`) |
|---|---|
| Product | `Atividade` |
| ConcreteProduct | `Leitura`, `TesteFormativo`, `ParticipacaoForum`, `Entrega` |
| Creator | `CriadorAtividade` (`construir()` valida os campos comuns e chama o factory method `criar_atividade()`) |
| ConcreteCreator | `CriadorLeitura`, `CriadorTesteFormativo`, `CriadorParticipacaoForum`, `CriadorEntrega` |

As analíticas `percentagem_roteiro`, `topicos_concluidos`, `atividades_concluidas`, `atividades_em_atraso` e `em_dia_topico_atual` são calculadas a partir destes objetos. O contrato de analíticas não mudou.

Para acrescentar um tipo novo: criar a subclasse de `Atividade`, a subclasse de `CriadorAtividade` e registá-la em `CRIADORES`.

## Padrão de estrutura: Composite

O roteiro é uma árvore: a UC tem tópicos e cada tópico tem atividades. Todos os nós respondem às mesmas perguntas (`contar_atividades`, `contar_concluidas`, `contar_em_atraso`, `percentagem`, `concluido`), e os grupos respondem somando os filhos. O `MotorProgresso` (`dominio.calcular_progresso`) e a página qualitativa `pagina_progresso` usam essa interface sem distinguir folhas de grupos.

| Papel no GoF | Classe |
|---|---|
| Component | `ElementoRoteiro` (`roteiro.py`) |
| Leaf | `Atividade` e subclasses (`atividades.py`, criadas pelo Factory Method) |
| Composite | `GrupoRoteiro`, com `Topico` e `RoteiroUC` (`roteiro.py`) |
| Client | `dominio.calcular_progresso`, `dominio.pagina_qualitativa` |

Segui a variante "segura" do GoF: `adicionar()` e `remover()` só existem nos grupos. Depois do debate no fórum, cada grupo passou a declarar em `aceita()` que filhos admite (a UC aceita tópicos; um tópico aceita só atividades) e `adicionar()` recusa logo os outros. Um grupo vazio devolve percentagem `None` e não conta como concluído. Os valores das analíticas são os mesmos do Tópico 4; mudou a forma de os calcular.

## Executar localmente

```
pip install -r requirements.txt
python app.py
```

O servidor fica em http://localhost:5000.

## Publicar no Render

1. Criar um repositório no GitHub (por exemplo `bussola-ap`) e enviar estes ficheiros.
2. Em https://dashboard.render.com: New → Web Service → ligar o repositório.
3. Configuração: Branch `main`, Runtime `Python 3`, Build Command `pip install -r requirements.txt`, Start Command `gunicorn app:app`, plano Free.
4. Esperar pelo deploy e abrir o URL gerado (por exemplo `https://bussola-ap.onrender.com/`).

No plano gratuito o serviço hiberna sem uso; o primeiro pedido pode demorar cerca de um minuto.

## Testar

Testes automáticos (Factory Method, Composite e os serviços):

```
python -m unittest -v
```

Contra o servidor publicado:

```
curl https://<url>/json-params
curl https://<url>/analytics-list
curl "https://<url>/deploy?activityID=teste1"
curl -X POST https://<url>/analytics -H "Content-Type: application/json" -d "{\"activityID\": \"teste1\"}"
```

A página de configuração abre-se diretamente no browser: `https://<url>/configuracao`.

## Estrutura

- `app.py`: rotas HTTP; corresponde ao AdaptadorInvenRA da arquitetura do Tópico 3.
- `roteiro.py`: padrão Composite (Component, Composite: `GrupoRoteiro`, `Topico`, `RoteiroUC`).
- `atividades.py`: padrão Factory Method (Product, ConcreteProducts, Creator, ConcreteCreators); as atividades são as folhas do Composite.
- `dominio.py`: parâmetros, contrato de analíticas, catálogo de UC, roteiro de exemplo, montagem da árvore, instâncias, cálculo do progresso e analíticas (versão simplificada de GestorInstancias, GestorRoteiros, MotorProgresso e ServicoAnalytics). Nesta fase os dados ficam em memória.
- `test_bussola.py`: testes automáticos.
