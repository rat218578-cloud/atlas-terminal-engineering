# Contrato de adaptadores de provedores

Cada adaptador declara ID, documentação oficial, estado de licença/termos, atribuição, autenticação, limites de taxa, cobertura, periodicidade e restrições de retenção/redistribuição.

A interface `ProviderAdapter` retorna observações canônicas com `source_id`, `retrieved_at` e timestamp de evento. Campos ausentes permanecem nulos — nunca são convertidos em zero nem estimados. Cada execução deve gerar um registro de ingestão auditável.

A ativação exige estado de licença `approved`, `open` ou `public-domain` e configuração explícita `enabled=true`. Estado `unreviewed`, documentação desconhecida ou provedor desativado bloqueiam a ingestão. Revisar termos por fonte antes de habilitar.

Não incorporar código, credenciais, endpoints privados ou dados proprietários da Bloomberg. Importações de EXE/APK/scripts permanecem passivas; nenhum arquivo importado é executado.
