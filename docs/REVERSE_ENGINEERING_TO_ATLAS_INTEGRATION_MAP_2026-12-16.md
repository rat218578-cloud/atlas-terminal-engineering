# Mapa de integração — engenharia reversa → ATLAS independente
Data: 2026-12-16
Status: mapa de arquitetura e decisões de integração; não representa cópia do software analisado.

## Objetivo
Consolidar as descobertas verificadas no dossiê e usá-las como referência de engenharia para implementar componentes próprios no ATLAS. A engenharia reversa do componente CARIN explica principalmente empacotamento, manifests, armazenamento, cache, integridade e atualização. Ela **não revela as funções financeiras do Terminal** (cotações, gráficos, notícias, calendário, ordens, etc.).

## Evidência de origem e limites
- Binário principal analisado neste dossiê: car_component3.exe, 10.297.344 bytes, SHA-256 39ca11785df6b6821a748b45402f49b67a5d62f30ee1e50f6fb6534554ddbda7.
- C.1: 2.554 registros e 9.508 blocos validados; encoder reproduzido byte a byte em 2.554/2.554 blobs.
- P.1/D.1: 1.477/1.477 patches BSDIFF43 aplicados e conferidos por tamanho/SHA-256; 218.784.257 bytes reconstruídos.
- CMS: 3/3 assinaturas verificadas; OCSP: 3 respostas analisadas nos relatórios.
- Etapa 8 fechada somente para car_component3.exe: não foi provada uma cadeia Repository → HTTP/TLS, nem endpoint Bloomberg. O updater/launcher separado não está no corpus analisado.
- A fórmula completa de StorageKey/FileKey e o ciclo dinâmico do cache continuam parcialmente abertos.

## Quebra-cabeça: correspondência entre evidência e ATLAS

| Peça observada na engenharia reversa | O que está comprovado | Correspondência independente no ATLAS | Decisão |
|---|---|---|---|
| Package / InstallManifest / PatchManifest | Contêiner e manifestos descrevem componentes, versões, arquivos, chaves, hashes, tamanhos e intenção | Catálogo de provedores, contratos de dados e metadados de datasets | Reaproveitar o conceito de manifesto tipado; não reutilizar formatos/código proprietários |
| CMS / assinatura / OCSP | Validação de assinatura/cadeia e tratamento de respostas OCSP nos artefatos analisados | Proveniência, hashes e validação de certificados de conectores quando aplicável | Separar integridade do conteúdo, identidade do provedor e licença de uso; uma assinatura não concede licença de dados |
| Repository / cache | Lookup de componentes, carregamento lazy de manifests, persistência de metadados e cache local | provider, series_metadata, series_observation, data_lineage, SQLite | Evoluir para repositório de datasets com cache por fonte/período e política de expiração |
| Updater: full vs diff | Decisão entre arquivo completo e patch conforme estado/base | Atualização de datasets por cursor/checkpoint e sincronização incremental | Implementar sincronização incremental própria; não usar BSDIFF para dados financeiros sem necessidade |
| BSDIFF43 | Algoritmo aplicado e validado em 1.477 alvos | Sem correspondência direta no MVP financeiro | Manter como conhecimento de engenharia de atualização; não incluir no runtime do terminal agora |
| Decoder / encoding | Conteúdo codificado é decodificado antes de validar hash/tamanho | Adaptadores de provedores e normalizadores (JSON/CSV/XML/Parquet etc.) | Contrato de adaptador + validação de esquema; somente formatos públicos/autorizados |
| Storage / DiskStorage | Armazenamento local em %ProgramData%/BLP/ContentArchive para o componente analisado | SQLite em %LOCALAPPDATA%/ATLAS/terminal.db e futuro cache local de conteúdo | Manter armazenamento ATLAS separado; nunca gravar na estrutura Bloomberg |
| Hash / FileKey / integridade | SHA-256, tamanho e coerência entre metadados/conteúdo; derivação completa da chave ainda não fechada | SHA-256 de ingestão, URL de origem, timestamp e linhagem | Já implementado em app/ingestion.py; ampliar para hash de payload bruto e normalizado |
| HTTP/TLS / proxy | Infraestrutura OpenSSL genérica existe; vínculo com Repository não provado | app/providers/* e conectores oficiais do ATLAS | Implementar HTTP próprio com timeouts, retry, TLS padrão e limites; não inferir endpoint privado |
| UI / funções financeiras | Não demonstradas pelo car_component3.exe analisado | React workstation atual | Precisam ser construídas com requisitos e fontes independentes |

## Fluxo-alvo do ATLAS
1. Provider registry — fonte, jurisdição, licença, atribuição, limites e estado habilitado.
2. Connector — coleta somente de API/arquivo oficial autorizado, com timeout, retry e rate limit.
3. Raw evidence store — guarda payload original, URL, horário de coleta e SHA-256, conforme os termos permitirem.
4. Parser / normalizer — converte formatos públicos para esquemas internos versionados.
5. Validation — schema, unidade, moeda, calendário, duplicidade e consistência temporal.
6. Repository/cache — datasets por fonte, entidade, série e período; checkpoints idempotentes.
7. Domain services — macro, calendário, instrumentos, cotações licenciadas, empresas e notícias licenciadas.
8. API / workstation — entrega dados com origem, horário, atraso e limitações visíveis.
9. Audit / lineage — trilha de coleta, transformação, hash e versão do adaptador.

## Estado atual do código ATLAS
- Implementado: FastAPI, SQLite, React/TypeScript/Vite, registry de provedores, catálogo local de empresas/identificadores, endpoints de calendário e pesquisa, watchlist no navegador.
- Implementado e testado: adaptador de leitura BCB SGS OData; persistência idempotente com gate de licença, hash SHA-256 e linhagem.
- Ainda pendente: provedor real de calendário, cotações/histórico com licença, notícias, conectores oficiais de empresas, autenticação, scheduler, alertas e hardening.
- Testes atuais registrados no projeto: 14 aprovados; build frontend concluído.
- Desktop: shell pywebview/Edge WebView2 em desktop/main.py; compilação nativa Windows via workflow.

## Próximas peças técnicas a integrar
1. Criar contrato comum ProviderAdapter (metadata, fetch, normalize, validate, attribution).
2. Criar cache de respostas brutas com TTL e chave própria ATLAS (provider + dataset + query + schema_version).
3. Completar linhagem para registrar hash bruto e hash normalizado.
4. Implementar checkpoints/retries sem ignorar o gate de licença.
5. Só depois ligar os serviços financeiros à UI; nenhuma cotação/evento deve ser inventada.
6. Obter e analisar estaticamente os módulos adicionais do aplicativo apenas quando estiverem disponíveis no corpus; não declarar o Terminal completo com base em car_component3.exe.

## Critério de aceite
Cada módulo ATLAS precisa ter: código independente, teste unitário/contrato, origem de dados documentada, licença revisada quando aplicável, proveniência e comportamento de falha explícito. Toda conclusão da engenharia reversa deve ser rotulada como comprovada, validada em arquivos, inferência ou pendente.
