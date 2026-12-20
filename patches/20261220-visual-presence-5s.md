# Presença visual experimental de 5 segundos

Operador esclareceu que o timeout é exclusivamente visual; nenhuma alteração no XLXD, nos protocolos, nas sessões ou no tráfego. Observador passivo de metadados UDP, sem armazenar pacotes, com estado temporário em /run. A API continua usando o XML/log como fonte de estações e aplica a janela de 5 s apenas ao indicador ONLINE/OFFLINE de endpoints observados sem ambiguidade. Contagem de conexões preservada; falhas, dados vencidos ou endpoints não identificados usam o estado oficial.

Medição prévia: DMR MMDVM ~10 s; YSF/DCS ~5 s; DExtra ~2 s; DPlus ~1 s. A oscilação visual é esperada, sobretudo DMR, por solicitação expressa do operador. A janela de 5 s mais a consulta da página (~1 s) é nominal, não garantia de desconexão física.

Testes: lint PHP/Python, validação systemd, 7 casos de lógica, observador passivo verificando seis famílias de protocolo, 5 consultas HTTP sem erro, total real 82 permaneceu constante e PID do XLXD 779305 permaneceu inalterado. Rollback: restaurar presence.php.original após conferir ausência de edições concorrentes; desativar apenas xlx026-panel-presence.service. Nenhuma promoção da main: patch dependente do primeiro patch de presença e da base de produção divergente.
