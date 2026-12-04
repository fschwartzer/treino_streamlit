# Meu Treino — Streamlit

Aplicativo pessoal para a rotina de cinco fichas A–E (terça, quarta, sexta, sábado e domingo). Interface responsiva, tema escuro, checklist, registro opcional de carga e repetições por série, histórico, próxima ficha, exportação CSV e backup JSON.

## Publicar no Streamlit Community Cloud

1. Crie um repositório no GitHub, por exemplo `meu-treino` (público ou privado conforme a disponibilidade da sua conta).
2. Descompacte este ZIP e envie **todo o conteúdo** da pasta `treino_streamlit` para a raiz do repositório. Inclua `browser_store/`, `rest_timer/`, `assets/` e `.streamlit/`.
3. Acesse https://share.streamlit.io/ e conecte sua conta GitHub.
4. Selecione **Create app / Deploy a public app from GitHub** (ou a opção correspondente à sua conta), repositório, branch `main` e arquivo principal `app.py`.
5. Clique em Deploy. Nenhum segredo, API key ou banco de dados é necessário. A dependência está em `requirements.txt`.
6. Abra o aplicativo no navegador do celular, fora de modo anônimo. Pode adicionar o endereço à tela inicial pelo menu do navegador.

## Executar localmente

Python 3.11 ou 3.12 recomendado:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Como funciona

- A primeira ficha sugerida é A; é possível escolher qualquer ficha para começar.
- Depois de encerrar uma sessão, o aplicativo avança na sequência A–B–C–D–E–A, independentemente do dia. O dia da semana é apenas uma referência. Finalização parcial exige confirmação e também avança; descarte não avança.
- O treino apresenta um exercício por vez. Toque em **Série 1**, **Série 2** etc. para registrar a conclusão. Toque novamente para desmarcar. A última série conclui automaticamente o exercício e seleciona o próximo pendente; o seletor e os botões Anterior/Próximo permitem retornar. Abra **Imagens e execução** ou **Registrar cargas e repetições (opcional)** quando precisar. Salve os valores antes de trocar de exercício. Preencha a carga com convenção consistente; não há cálculo de tonelagem para evitar ambiguidades em halteres e máquinas.
- Cardio opcional nas fichas A/C/D. Não entra no progresso obrigatório.
- Cada alteração salva é enviada a um componente local que grava JSON no `localStorage` do navegador. O servidor não possui banco persistente. Os dados passam pela sessão Streamlit durante o uso; não há autenticação própria ou sincronização entre dispositivos. O backup permite migração manual. Navegação anônima, limpeza do site, troca de domínio ou bloqueio de armazenamento podem eliminar/impedir a persistência. Faça backups periódicos. Não use o modo anônimo.
- Os campos numéricos só são gravados após clicar em **Salvar registros**. As marcações de séries são salvas imediatamente. Backups anteriores são migrados: exercícios já concluídos têm todas as séries marcadas; nos demais, nenhuma série é inferida como concluída. Aguarde a confirmação visual de gravação antes de fechar.
- Se o componente falhar, é possível continuar na sessão e baixar um backup manual.

## Imagens e personalização

As fotografias de início/fim são referenciadas pelos caminhos verificados do [Free Exercise DB](https://github.com/yuhonas/free-exercise-db), cujo repositório declara o conjunto de domínio público. Elas são carregadas diretamente a partir de `raw.githubusercontent.com`, portanto necessitam de conexão e dependem da disponibilidade do serviço. Não houve verificação visual de cada fotografia. A ordem das duas posições pode variar. A mobilidade de bastão e o cardio possuem esquemas SVG locais; mobilidade escapular foi especificada como movimento na barra. A remada apoiada utiliza a variante com halteres no banco inclinado. Confira amplitude e técnica com o instrutor.

Para baixar as fotografias para o próprio repositório (opcional, execute em uma máquina com internet):

```bash
python cache_photos.py
```

Envie a pasta `assets/photos/` junto ao restante do projeto. O app usa as imagens locais se disponíveis e, caso contrário, utiliza os links externos. A autoria/licenciamento original das fotos deve ser conferida se houver redistribuição pública dos arquivos.

O plano está em `plan.py`. As regras e validação do histórico estão em `model.py`; o armazenamento local em `browser_store/index.html`. Para modificar a estrutura das fichas, faça backup e considere migrar os registros antigos antes de alterar identificadores ou número de séries.

## Testes

`python -m unittest -v test_model.py` testa a sequência, conclusão, recuperação de estado e rejeição de backups inválidos. O funcionamento visual e a persistência via iframe devem ser validados no navegador real: inicie A, marque uma série, recarregue a página, verifique o registro, marque as séries restantes e confira o avanço automático, conclua A e confirme a próxima ficha B. Teste também o backup/restauração. O ambiente de geração não possui Streamlit instalado nem acesso direto à internet, portanto não foi possível executar a aplicação ou validar imagens e o navegador de ponta a ponta.

## Cronômetro de descanso

Há um único cronômetro compacto para o treino, exibido acima do exercício. Ele inicia automaticamente com o intervalo prescrito ao concluir uma série (inclusive a última, se houver intervalo). O contador continua associado ao exercício anterior ao avançar automaticamente. É possível tocar em **Descanso** ou **Reiniciar** e ajustar manualmente o campo de segundos (5–600); o ajuste manual vale para o descanso iniciado manualmente. **Cancelar** interrompe o intervalo. O cronômetro usa um horário final absoluto, não provoca reruns a cada segundo e tem altura fixa, sem scroll interno. Ao zerar, apresenta aviso visual. Não há aviso sonoro ou garantia de notificação com a tela bloqueada. Teste o layout em seu celular após atualizar.
