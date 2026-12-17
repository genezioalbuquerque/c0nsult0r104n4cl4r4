CONSULTÓRIO DIGITAL - Dra. Ana Clara Batista
============================================
Cirurgiã-Dentista | CRO-RN 6746 | Lagoa d'Anta - RN | WhatsApp (84) 99627-0072 | @draanaclarabbatista

Sistema web (uma página só) que gera os documentos do consultório em PDF. Roda no navegador,
sem servidor, sem banco de dados e sem login. Publicado pelo GitHub Pages.

Estrutura (mantenha tudo na mesma pasta do repositório)
  index.html            o sistema (HTML, CSS e JavaScript)
  lib/                  jsPDF 2.5.1, pdf-lib 1.17.1 e a fonte Inter (sem depender de site externo)
  docs/                 PDFs-modelo (preenchimento automático e modelos para imprimir)
  logo.png              logo colorida (ouro e bronze)    logo-branca.png   logo para fundo escuro
  logo-horizontal.png   logo colorida na horizontal      marmore.jpg       papel Mármore (fundo branco, veios dourados bem claros)
  marca-dagua.png       símbolo da logo, bem claro       monograma.png     "AC" bem claro (papel Padrão)
  foto.png              foto da Dra. (plano de tratamento, orientações e folder)
  fonte/                scripts que geram a identidade e refazem os PDFs de docs/

Paleta (opção A, ouro e bronze)
  Bronze #A47B25 (títulos e barras) · ouro #D4AF37 (destaques e filetes) · champanhe #BC9C57 ·
  ouro oliva #C9B037 · cinza-claro #F3F3F3 (fundo da tela) · texto #3A3226

Como publicar no GitHub Pages
1. Settings > Pages. Em "Branch", escolha "main" e a pasta "/ (root)". Salve.
2. Em 1 a 2 minutos o endereço aparece em Settings > Pages.
3. No tablet, abra o endereço e, em Configurações, envie o carimbo e a rubrica (PNG sem fundo).

Privacidade (importante)
- O endereço do GitHub Pages é público, e os PDFs da pasta docs também. São modelos em branco.
- Pacientes, orçamentos, tabela de preços, modelos de prescrição, histórico, CPF da dentista (recibo),
  carimbo e rubrica ficam SOMENTE no navegador do aparelho (localStorage, chave "consultorio_anaclara").
  Nunca coloque nada disso no repositório.
- Limpar os dados do navegador apaga tudo: use Configurações > Exportar backup com frequência.
- Cada aparelho tem os seus próprios dados (não há sincronização).

Preenchimento automático
Termo de consentimento, contrato, encaminhamento completo e orientações ao paciente saem do PDF
de docs/ já com os dados do paciente. Assinaturas, rubricas e o CPF da dentista ficam em branco.
O prontuário é preenchido à mão (de propósito, não é automático).
O folder de clareamento não tem preço fixo: o valor vem da Tabela de preços (ou dos campos da tela)
e é escrito no PDF na hora de gerar. Em branco, saem linhas para preencher à mão.

Protocolos e medicação
Os textos não trazem protocolo clínico nem doses: a Dra. usa o protocolo dela e escreve a
medicação na prescrição. No termo de clareamento, o item 1 tem linhas para produto, concentração,
número de sessões e intervalo.
A Dra. não faz implante: não há termo de implante; nos exames de imagem, a finalidade "Implantes"
virou "Ortodontia"; nos exames de sangue e no registro cirúrgico do prontuário, a opção de implante saiu.
O encaminhamento mantém "Implantodontia", e o odontograma, a sigla "Imp" (implante já existente).
Nas orientações de aparelho removível e de clareamento caseiro, o tempo de uso e o gel ficam em
linhas para a Dra. escrever.

Termos emitidos (grupo TERMOS do menu lateral)
  Consentimento geral, tratamento ortodôntico, clareamento dental, exodontia de siso, prótese dentária,
  recusa de tratamento e autorização de uso de imagem. No termo ortodôntico, o aparelho indicado e o
  tempo estimado são opcionais: em branco, saem linhas para preencher à mão.

Orientações ao paciente (docs/)
  Ortodontia       aparelho ortodôntico fixo; aparelho ortopédico ou removível (vale para a contenção)
  Clareamento      clareamento caseiro supervisionado; pós-clareamento de consultório
  Pós-operatório   exodontia, cirurgia oral, restaurações (com e sem anestesia)
As de ortodontia e a do clareamento caseiro são geradas por fonte/gerar_orientacoes.py, no mesmo
visual das outras; os textos ficam no próprio script.

Papéis dos documentos emitidos (escolha na tela de cada documento)
  Padrão          fundo branco com o monograma "AC" bem claro (vem marcado de início)
  Mármore         veios dourados bem claros sobre fundo branco
  Marca d'água    o símbolo da logo, grande e bem claro, no centro
Nos PDFs de docs/, o símbolo aparece bem claro só nos termos de consentimento e no contrato
(as folhas com muitas caixas ficam sem).

Carimbo e rubrica
Envie em Configurações os dois PNGs (pretos, sem fundo e do mesmo tamanho, alinhados um sobre o
outro). O carimbo sai com 3,8 cm de largura, centrado em cima da linha de assinatura, e a rubrica
cai por cima dele. Os arquivos não ficam no repositório.

Para refazer a identidade ou os PDFs de docs/
  python3 fonte/gerar_identidade.py --foto FOTO.jpg   # logo, papéis, marca d'água, monograma e foto
  python3 fonte/refazer_docs.py PASTA_DOS_ORIGINAIS    # aplica a identidade nos PDFs-modelo
  python3 fonte/gerar_orientacoes.py                   # orientações de ortodontia e clareamento caseiro
A logo vem da logo original da Dra., vetorizada (fonte/logo-vetor.svg e fonte/logo-mascara.png).
Os PDFs-modelo originais são os da pasta docs/ do sistema do Dr. Genézio (mesmo layout).
Os PDFs de docs/ mantêm o mesmo layout dos originais, então os mapas de coordenadas do index.html
continuam valendo, com duas exceções: no termo de consentimento, a página de implante sai e as
seguintes sobem uma posição; e a data dos termos, do contrato e do encaminhamento foi deslocada
para a direita, porque "Lagoa d'Anta - RN" é mais comprido que o nome da cidade dos originais.
Se algum PDF mudar de layout, recalcule o mapa e confira visualmente.
O ditado por voz funciona no Chrome e no Edge. Teste cada documento antes de usar com pacientes.
