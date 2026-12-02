SIMULADOR LORENA FINANCEIRA
===========================

PARA USAR (quem recebe o programa)
1. Se recebeu em ZIP: clique com o botao direito no ZIP > Propriedades >
   marque "Desbloquear" > OK. Depois extraia TUDO (Extrair tudo).
2. De dois cliques em INSTALAR.bat. Ele cria o atalho "Simulador Matias Group"
   na Area de Trabalho e abre o programa.
3. Na aba "Vendedores", cadastre os nomes da equipe (so na primeira vez).

Os cadastros (vendedores, produtos, bancos) ficam salvos em:
  %APPDATA%\Simulador Matias Group\dados.json
Atualizar o programa NAO apaga os cadastros.

SE O WINDOWS MOSTRAR "O Windows protegeu o computador"
  Clique em "Mais informacoes" > "Executar assim mesmo".
  Isso acontece porque o programa e novo e nao tem assinatura digital paga.
  Se o antivirus bloquear, restaure o arquivo da quarentena e envie-o para
  analise em https://www.microsoft.com/wdsi/filesubmission (marcando como
  "falso positivo"). Nao e necessario desativar o antivirus.
  caso o windows ainda assim continua barrando o sistema, o ideal é desligar o controle inteligente de aplicativos e serviços via configurações. 

PARA GERAR O PROGRAMA (quem desenvolve)
1. Tenha o Python instalado (python.org, marcando "Add Python to PATH").
   Recomendado: Python 3.12 ou 3.13.
2. De dois cliques em 1_CRIAR_PROGRAMA.bat.
3. A pasta "Entrega" sera criada: compacte em ZIP e envie.

IDENTIFICACAO NO RODAPE DA IMAGEM
  Hoje o rodape mostra o CPF do responsavel. Quando a empresa tiver CNPJ,
  abra imagem.py no Bloco de Notas, localize a linha IDENTIFICACAO = ... e
  troque o texto (ex.: "CNPJ 00.000.000/0001-00"). Depois gere o programa de novo.

Fonte incluida: Poppins (licenca SIL OFL).
