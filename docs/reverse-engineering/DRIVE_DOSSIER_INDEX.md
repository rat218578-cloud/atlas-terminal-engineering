# ATLAS — índice consolidado do dossiê Bloomberg

Fonte: Google Drive → Analise_Bloomberg/DOSSIE_COMPLETO_IA_2026-12-15.

Este índice liga os relatórios técnicos ao código já existente do ATLAS. Os binários originais e os projetos Ghidra completos permanecem no Drive; não foram copiados para o GitHub.

## Evidências principais

- blpinst.exe: instalador PE de 1.349.642.456 bytes; relatório estático identifica Inno Setup 6.6.1 e assinatura Authenticode válida de Bloomberg LP. O instalador não foi executado. A extração integral do payload continua pendente.
- car_component3.exe: componente CARIN de 10.297.344 bytes. Os relatórios registram 2.554 registros C.1, 9.508 blocos, reprodução byte a byte de 2.554/2.554 blobs e aplicação/validação de 1.477/1.477 patches BSDIFF43.
- Repository local: caminho documentado como %ProgramData%\BLP\ContentArchive.
- Limite de rede: a cadeia de chamadas disponível não comprova ligação Repository→HTTP/TLS nem endpoint Bloomberg de produção. O binário separado de updater/launcher não está no corpus.
- ATLAS: terminal financeiro independente, com React/Vite, FastAPI, SQLite, testes e shell desktop Windows. A análise do componente de instalação não comprova funcionalidades financeiras do Bloomberg Terminal.

## Relatórios e artefatos no Google Drive

- 00_GUIA_E_STATUS/README_PRINCIPAL.md
- 02_DESCOMPILACAO_GHIDRA/ e revisao_funcoes_e_rastreamento/
- 03_REDE_E_TRANSPORTE/
- 04_CARIN_ARMAZENAMENTO/CARIN_MAPA_COMPLETO_ARQUITETURA_COMPONENTES_2026-12-15.md
- 04_CARIN_ARMAZENAMENTO/CARIN_PROGRESS_SUMMARY_2026-12-15.md
- 04_CARIN_ARMAZENAMENTO/CARIN_revalidation_and_ghidra_review_2026-12-15.md
- 08_REDE_CANDIDATOS/ETAPA_8_REPO_HTTP_TLS_CONCLUSAO.md
- 08_TERMINAL_INDEPENDENTE/ETAPA_10_STATUS_2026-12-16.md
- 08_TERMINAL_INDEPENDENTE/ETAPA_10_IMPLEMENTACAO_TERMINAL_v0.4_2026-12-16.md
- 09_ANALISE_BLPINST_1_3GB/RELATORIO_ANALISE_ESTATICA_BLPINST.md
- SHA256SUMS.txt

## Validação do projeto existente

- Frontend: npm ci e npm run build concluídos em apps/web/; Vite transformou 2.226 módulos.
- Backend: python -m pytest -q — 14 testes aprovados, com o bundle de produção presente.
- O EXE e o instalador Windows só podem ser considerados concluídos após o runner Windows do GitHub Actions gerar e verificar ambos.

## Regra de integridade

Não iniciar automaticamente EXE/APK recebidos. Não inventar endpoints, preços, notícias ou funcionalidades Bloomberg. Usar somente fontes de dados autorizadas e preservar a identidade independente do ATLAS.
