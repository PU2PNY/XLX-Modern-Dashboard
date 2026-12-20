# XLX026 — presença rápida (20/12/2026)

Patch aplicado em produção no painel ao vivo, sem alterar o daemon XLXD. O painel agora consulta uma API de presença independente a cada 1 s quando a página está visível. A API reconcilia a lista XML com os eventos de entrada e saída já reconhecidos no log do refletor, preservando conexões simultâneas, aliases RadioID e filtros de sessões internas. A atualização normal do histórico permanece como fallback.

Diagnóstico: XML regravado a cada ~10 s; histórico consultado a cada 5 s e cache PHP de 3 s. O evento de PU2PNY por YSF foi removido por timeout às 07:26:52. Não foi alterado o timeout de detecção do protocolo.

Testes: lint PHP e JS; seis fixtures (remoção, conexão simultânea, reconexão, entrada, evento antigo, remoção não relacionada); endpoint real servido com sucesso; 40 consultas HTTP consecutivas sem erro. Não houve mudança de presença durante essa janela; validação ponta a ponta por desconexão física permanece pendente.

ATENÇÃO: este é um patch de produção, não uma promoção da main. A main não contém as funções e âncoras presentes no painel atual; não aplicar automaticamente sem reconciliar ou testar contra a base correta. Backup no host: `/opt/xlx026-backups/presence-fast-20261220-073603` (app.js anterior); reversão restaura app.js e remove api/presence.php apenas após verificar que não houve mudanças concorrentes. Nenhum dado privado ou credencial incluído.
