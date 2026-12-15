# Morada: vitrine e comparador de imóveis

Data: 2026-12-14 · Situação: aguardando aprovação

## Por que estamos fazendo isto

Quem procura casa no Brasil vê o mesmo imóvel repetido em vários anúncios, às vezes com preços diferentes. O Morada mostra cada imóvel uma vez só, junta as ofertas e manda a pessoa para a imobiliária escolhida.

**Pedido pelo dono do projeto**
- Aplicar ao mercado de imóveis a lógica do Trivago.
- Ser comparador e vitrine ao mesmo tempo.
- Melhorar o que já existe e ter um visual profissional, no nível da biblioteca ProfitizeBuild.

**Meta**: o site é útil com uma única imobiliária (vitrine) e fica melhor a cada nova imobiliária na mesma cidade (comparador).

## Como os dois modos convivem

A pessoa não escolhe um modo. O que aparece depende de quantas imobiliárias anunciam o imóvel:

| Situação | O que aparece |
|---|---|
| Uma imobiliária anuncia | Cartão normal, com preço e nome da imobiliária |
| Duas ou mais anunciam | "A partir de R$ X", "3 imobiliárias anunciam" e a diferença entre o menor e o maior preço |

## Escolha de construção

1. **Chave de agrupamento no próprio anúncio (recomendada).** Cada anúncio ganha uma chave calculada a partir do endereço; a busca junta os iguais. Muda pouco o banco e se desfaz facilmente. Limite: endereço digitado de forma diferente pode não agrupar.
2. **Tabela separada de imóveis, com ofertas ligadas a ela.** Mais completa para histórico e correções, mas exige migrar dados e decidir quem manda nas informações do imóvel. Exagerada para o momento.
3. **Administrador junta tudo à mão.** Mais precisa, mas não cresce.

A escolha pela opção 1 é proposta minha. A aprovação deste documento a confirma. Se o agrupamento falhar demais na prática, a opção 2 é o próximo passo.

## Regra para reconhecer o mesmo imóvel

Dois anúncios são do mesmo imóvel quando coincidem:
- finalidade (venda ou aluguel) e tipo do imóvel;
- CEP, só números;
- número da rua;
- complemento, sem acentos, pontuação e palavras como "apto", "apartamento", "ap", "unidade" e "casa". "Apto 82" e "apartamento 82" viram "82". Bloco e torre são mantidos: "Bloco B apto 82" difere de "apto 82".

Para não juntar imóveis diferentes:
- apartamento, estúdio e comercial **sem complemento** nunca são agrupados;
- endereço sem número ("s/n") nunca é agrupado;
- o administrador pode marcar um anúncio como "manter separado";
- na dúvida, o site não junta. Um imóvel repetido incomoda; preços de imóveis diferentes lado a lado enganam.

Se a mesma imobiliária repetir o imóvel, as ofertas aparecem, mas ela conta uma vez só em "N imobiliárias".

## Telas

### Início
```
┌──────────────────────────────────────────────────────────┐
│ morada      Comprar  Alugar  Para imobiliárias    Entrar │
│                                                          │
│   (foto de casa brasileira ao entardecer, em camadas)    │
│   O mesmo imóvel,                                        │
│   todos os preços.                                       │
│ ┌──────────────────────────────────────────────────────┐ │
│ │ Comprar | Alugar                                     │ │
│ │ Onde?              Tipo      Quartos   [Buscar]      │ │
│ └──────────────────────────────────────────────────────┘ │
├──────────────────────────────────────────────────────────┤
│ Anunciados por mais de uma imobiliária (cartões)         │
│ Publicados recentemente (cartões)                        │
│ Como funciona · Para imobiliárias · Rodapé               │
└──────────────────────────────────────────────────────────┘
```
A primeira seção só aparece quando existem imóveis com duas ou mais ofertas.

### Resultados
```
┌ Filtros ────────┬ 48 imóveis em Pinheiros ── Ordenar: ▾ ┐
│ Preço           │ ┌───────┬──────────────────┬─────────┐ │
│ Tipo            │ │ foto  │ Apto 2 quartos   │ a partir│ │
│ Quartos         │ │       │ R. dos Pinheiros │ R$ 520k │ │
│ Banheiros       │ │       │ 64 m² · 1 vaga   │ 3 imob. │ │
│ Vagas           │ │       │                  │[Comparar│ │
│ Área            │ └───────┴──────────────────┴─────────┘ │
└─────────────────┴────────────────────────────────────────┘
```
- O campo "Onde?" sugere cidades e bairros com imóveis publicados e ignora acentos.
- Ordenação: mais recentes (padrão), menor preço, maior preço, maior área.
- Filtros e página ficam no endereço do navegador, para compartilhar e voltar.
- No celular, os filtros abrem em painel e o cartão fica empilhado.
- O botão diz "Comparar ofertas" ou, com uma só oferta, "Ver imóvel".
- Um imóvel entra no resultado se **alguma oferta** atender aos filtros. O preço mostrado vem só das ofertas que atendem; a página do imóvel mostra todas.

### Página do imóvel
- Galeria, título, endereço completo, características e descrição.
- Ofertas da mais barata para a mais cara: imobiliária, preço, condomínio, IPTU e botão "Ver na imobiliária", em nova aba.
- Com uma oferta, o mesmo espaço vira um cartão de contato com a imobiliária, sem linguagem de comparação.
- Condomínio ou IPTU ausente aparece como "não informado", nunca como zero.
- Título, fotos e descrição vêm da oferta aberta. Todo anúncio agrupado leva à lista completa.
- Se o imóvel saiu do ar, a página explica e oferece uma nova busca.

### Favoritos
Lista dos imóveis salvos. Salvar exige conta. O coração fica marcado se qualquer oferta do imóvel estiver salva; desmarcar remove todas as ofertas daquele imóvel. Um imóvel salvo que saiu do ar continua na lista como "indisponível".

### Painel da imobiliária
- Lista de anúncios com situação (em análise, publicado, recusado), cliques dos últimos 30 dias e motivo da recusa.
- Cadastrar, editar e excluir, com confirmação na exclusão.
- Mudar só preço, condomínio ou IPTU vale na hora. Mudar qualquer outro dado devolve o anúncio para análise.
- O painel só mostra anúncios da própria imobiliária.

### Painel do administrador
Fila de análise com os dados completos, aviso "será agrupado com estas ofertas", opção "manter separado" e botões aprovar e recusar. A recusa exige motivo.

### Conta
Entrar e criar conta passam a ser páginas. Depois de entrar, a pessoa volta para onde estava.

## Cliques e receita futura

"Ver na imobiliária" passa por um endereço do Morada, que registra o clique e redireciona para o link salvo no anúncio. Ficam guardados anúncio, imobiliária e horário; nenhum dado do visitante. Robôs conhecidos e cliques repetidos no mesmo navegador em 30 minutos não contam.

O endereço só aceita o identificador de um anúncio publicado, nunca um link enviado pelo visitante.

Esses números orientam a decisão de como cobrar. **Não servem ainda como base de cobrança**, que exigiria proteção contra fraude.

Regra para o futuro: destaque pago pode existir, sempre identificado como "Patrocinado", e nunca muda qual oferta é marcada como menor preço.

## Visual

Identidade própria. Não copiar nome, logo, cores ou textos do Trivago, nem reproduzir modelos pagos da ProfitizeBuild.

- **Clima**: fim de tarde numa casa brasileira. A abertura é cinematográfica; busca, resultados e painéis são claros e objetivos.
- **Cores**: fundo `#F5F6F7`, superfície `#FFFFFF`, texto `#17212E`, azul-noite `#16324F` para ações e terracota `#B9472A` apenas para menor preço.
- **Letra**: Onest, servida pelo próprio site, com números alinhados para comparar preços.
- **Do prompt Zênite**: camadas com profundidade, leve resposta ao cursor e entrada em sequência, só na abertura. Sem nuvens, painel de energia, hero preso à rolagem ou tela de espera.
- A busca pode ser usada imediatamente, sem esperar animação.
- Quem pede menos movimento no aparelho vê tudo parado.
- Sem foto, o cartão mostra um espaço neutro, nunca a foto de outro imóvel.
- Funciona de 375 px a telas largas, por teclado e com contraste legível.

## Mudanças por baixo

- Mantém React, Vite, TanStack Query, FastAPI, SQLAlchemy e PostgreSQL. Entram rotas no navegador e os testes de tela.
- Novos dados do anúncio: chave de agrupamento, "manter separado", motivo da recusa, condomínio, IPTU anual e até 10 links de fotos.
- Nova tabela de cliques. Excluir um anúncio preserva o total da imobiliária.
- Nova consulta pública de imóveis agrupados, com total e paginação **por imóvel**, além de detalhe, sugestões de local e redirecionamento. Ela substitui a busca pública atual.
- **Correção necessária:** a primeira migração manda criar o tipo `listing_type` duas vezes, e o PostgreSQL recusa a segunda. Isso deve impedir a criação do banco do zero; será corrigido e testado em banco limpo antes do resto.
- Anúncios existentes recebem a chave na migração.
- Um comando cria imobiliárias e imóveis fictícios, apenas em desenvolvimento. Os exemplos fixos saem da tela; se o serviço cair, o site mostra erro e "Tentar de novo".
- Todo o texto visível, inclusive mensagens de erro, fica em português. Código e API seguem em inglês.

## Fora desta etapa

Cobrança, anúncios pagos, envio de fotos, mensagens ou WhatsApp dentro do site, mapa, importação automática de outros portais, aplicativo, confirmação de e-mail, recuperação de senha e publicação na internet.

As pendências de segurança listadas em `SECURITY.md` continuam obrigatórias antes de abrir ao público.

## O que seria um fracasso

- Juntar imóveis diferentes como se fossem o mesmo.
- O site parecer vazio ou quebrado com uma só imobiliária.
- A animação atrapalhar a busca.
- Mostrar imóveis inventados como reais.

## Ordem de construção

1. Banco, agrupamento e consultas, com testes em PostgreSQL de verdade.
2. Identidade visual e tela de início. **Parada para você ver e aprovar o visual.**
3. Resultados, página do imóvel, cliques e favoritos.
4. Painéis da imobiliária e do administrador.
5. Revisão de experiência, celular, acessibilidade e segurança.

## Pronto quando

- Três imobiliárias com o mesmo imóvel geram um cartão, com o menor preço correto e três ofertas.
- Um imóvel com uma só oferta aparece sem linguagem de comparação.
- Dois apartamentos do mesmo prédio não se juntam, inclusive sem complemento.
- "Sao Paulo" encontra "São Paulo".
- Uma imobiliária não lê nem altera anúncio de outra.
- O clique leva ao link certo e aparece no painel.
- O caminho cadastrar, aprovar, encontrar, comparar e sair funciona no navegador, no computador e no celular.
- Testes, verificação de tipos e build passam.

## A cargo de quem constrói

Nomes internos, organização dos arquivos, bibliotecas de rota e de teste, textos menores e a escolha da foto de abertura, desde que tenha licença de uso e fique guardada no projeto.
