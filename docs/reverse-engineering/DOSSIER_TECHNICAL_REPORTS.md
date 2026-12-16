# Dossiê técnico consolidado — Bloomberg static analysis / ATLAS

Fonte: Google Drive / Analise_Bloomberg/DOSSIE_COMPLETO_IA_2026-12-15.
Os arquivos abaixo foram reunidos sem reescrever seu conteúdo técnico. Os binários e projetos Ghidra integrais permanecem no Drive.

---

# Relatório estático do blpinst.exe

Arquivo de origem: 09_ANALISE_BLPINST_1_3GB/RELATORIO_ANALISE_ESTATICA_BLPINST.md

# Análise estática inicial — blpinst.exe

Data da análise: 2026-12-15

## Identificação e integridade
- Arquivo original: `Analise_Bloomberg/blpinst.exe`
- Tamanho: 1,349,642,456 bytes (1.350 GB decimal; 1.257 GiB)
- SHA-256: `8fb4a4e9a8f23e5dcdf31d904cfa40ddd7a455845f946a32f73b68727904bd4e`
- Formato: PE32 GUI, Intel 80386, 11 seções
- Timestamp PE: 1763557884
- ImageBase: `0x400000`
- Entry point RVA: `0xAFE60`
- Subsistema: Windows GUI
- FileDescription/ProductName: Bloomberg Terminal
- FileVersion: 2.0.0.0 / ProductVersion: 2.0
- Comentário de versão: This installation was built with Inno Setup.

## Seções PE
- `.text`: RVA `0x1000`, virtual `0xAD70C`, raw `0xAD800`, entropy 6.393
- `.itext`: RVA `0xAF000`, virtual `0x17F0`, raw `0x1800`, entropy 6.214
- `.data`: RVA `0xB1000`, virtual `0x3F3C`, raw `0x4000`, entropy 5.178
- `.bss`: RVA `0xB5000`, virtual `0x72F0`, raw `0x0`, entropy 0.000
- `.idata`: RVA `0xBD000`, virtual `0x1028`, raw `0x1200`, entropy 4.773
- `.didata`: RVA `0xBF000`, virtual `0x1A4`, raw `0x200`, entropy 2.754
- `.edata`: RVA `0xC0000`, virtual `0x71`, raw `0x200`, entropy 1.246
- `.tls`: RVA `0xC1000`, virtual `0x18`, raw `0x0`, entropy 0.000
- `.rdata`: RVA `0xC2000`, virtual `0x5D`, raw `0x200`, entropy 1.377
- `.reloc`: RVA `0xC3000`, virtual `0x11448`, raw `0x11600`, entropy 6.707
- `.rsrc`: RVA `0xD5000`, virtual `0x1AA1C`, raw `0x1AC00`, entropy 3.074

## Contêiner do instalador
- String de dados Inno Setup: `Inno Setup Setup Data (6.6.1)`.
- Offset table localizada em `0xDFE64`, revisão 2.
- `Offset0` (setup-0.bin): 1,348,527,739 (`0x5060E67B`).
- `Offset1` (setup-1.bin): 921,088 (`0xE0E00`).
- `OffsetEXE` (setup engine comprimido): 1,348,572,346 (`0x506194BA`).
- Distância entre os inícios dos blocos setup-1 e setup-0: 1,347,606,651 bytes (1.348 GB). Isso indica um grande bloco de dados incorporado; ainda precisamos decodificar a tabela de arquivos para saber exatamente o conteúdo.

## Imports relevantes
- kernel32.dll, com funções de processo, arquivos, threads, memória, recursos e carregamento dinâmico.
- user32.dll / comctl32.dll, interface Win32.
- advapi32.dll, tokens e Registro do Windows.
- oleaut32.dll, automação/Variant/SafeArray.

## Strings identificadas
- `Bloomberg Setup V2.20`.
- `SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\wintrv.exe`.
- `SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\winblp.exe`.
- `SOFTWARE\Bloomberg L.P.\Components`.
- `SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce`.
- `patchw32.dll`, `blprst.exe`, `ttlsupd\carext.dll`, `ttlsupd\bbxlinst_32.dll`, `ttlsupd\bxlain.exe`.
- Mensagens de atualização, restauração, encerramento do Bloomberg e prevenção de inicialização durante atualização.

## Artefatos gerados
- `blpinst_strings_ascii_filtered.txt`
- `blpinst_strings_utf16le_filtered.txt`
- `pe_resources.json`

## Limitações e próximo passo
- O instalador original NÃO foi executado nem alterado.
- `innoextract 1.9` falhou porque não reconhece a revisão 2 da tabela de offsets. Isso não prova corrupção: a versão do formato detectada é 6.6.1.
- O parser `inno7-unpack` não é adequado para extrair o payload deste Inno 6.6.1; sua execução não produziu arquivos.
- O extrator `innounp` 2.72.0 anuncia suporte até Inno Setup 7.2.0-preview-1 e inclui suporte a 6.6.1, mas a execução via Wine no Colab falhou por erro de IPC/socket do ambiente. O binário original continua intacto.
- Próximo objetivo: obter uma execução compatível do `innounp` ou implementar a leitura do formato 6.6.1 para listar e extrair os arquivos incorporados, então classificar EXEs/DLLs e comparar funções com os componentes já analisados.

**Conclusão provisória:** o `blpinst.exe` é um instalador Bloomberg Terminal baseado em Inno Setup 6.6.1, com referências a vários executáveis e DLLs de instalação/atualização e um grande bloco de dados embutido. A extração integral ainda não foi concluída.


## Inventário adicional de binários referenciados por strings
Foram encontrados 17 nomes/caminhos únicos de executáveis e bibliotecas; referências não significam que todos os arquivos estejam presentes no pacote.

- `Paths\winblp.exe`
- `Paths\wintrv.exe`
- `bbus22.3.72\blpinst.exe`
- `bbus22.3.72\update.exe`
- `blpinst.exe`
- `blprst.exe`
- `carExt.dll`
- `installer.exe`
- `patchw32.dll`
- `ttlsupd64\bbxlinst_32.dll`
- `ttlsupd64\bxlain.exe`
- `ttlsupd64\carext.dll`
- `ttlsupd\bbxlinst_32.dll`
- `ttlsupd\bxlain.exe`
- `ttlsupd\carext.dll`
- `winhttp.dll`
- `wintrv.exe`

O caminho `bbus22.3.72\` aparece associado a `blpinst.exe` e `update.exe`; é um identificador de diretório/versão observado, ainda não confirmado como versão comercial do terminal.

## Assinatura Authenticode
- Tabela de certificado PE: offset `0x5071BE68`, tamanho 10864 bytes.
- `osslsigncode verify` confirmou `Signature verification: ok`, `Timestamp Server Signature verification: ok`, `Signature CRL verification: ok` e `Succeeded` (1 assinatura verificada).
- Signatário: `Bloomberg LP`, certificado DigiCert Trusted G4 Code Signing RSA4096 SHA384 2021 CA1. Horário de assinatura: 20/10/2026 19:14:12 UTC; timestamp: 19:14:13 UTC.
- Digest Authenticode SHA-256 atual coincide com o calculado. Resultado registrado em `authenticode_verification.txt`.

---

# Mapa completo da arquitetura CARIN

Arquivo de origem: 04_CARIN_ARMAZENAMENTO/CARIN_MAPA_COMPLETO_ARQUITETURA_COMPONENTES_2026-12-15.md

# CARIN — Mapa completo da arquitetura e dos componentes

**Data:** 15/12/2026  
**Escopo:** `car_component3.exe` (10.297.344 bytes; SHA-256 `39ca11785df6b6821a748b45402f49b67a5d62f30ee1e50f6fb6534554ddbda7`), artefatos CARIN do instalador e resultados estáticos/dados validados no dossiê.  
**Método:** Ghidra 12.2, pseudocódigo/disassembly, inspeção de manifestos e validações independentes. O executável não foi iniciado e não foram feitas requisições a serviços Bloomberg.

## 1. Resultado executivo

O núcleo examinado pode ser organizado em oito domínios funcionais: **Package/Manifest**, **assinatura e confiança**, **Repository/cache**, **Updater**, **Patch**, **Storage/Decoder**, **integridade/identidade de conteúdo** e **infraestrutura HTTP/TLS genérica**. O caminho local de instalação e atualização está reconstruído em nível funcional, incluindo lookup de componentes, carregamento validado de manifests, persistência de estado, escolha entre arquivo completo e diff, aplicação BSDIFF43 e verificação do resultado.

A arquitetura de rede não está fechada: OpenSSL HTTP/TLS e wrappers existem no binário, mas não foi demonstrada uma cadeia de chamadas que os conecte ao Repository/Updater. Portanto, **não** desenhar HTTP como dependência comprovada do Repository. O mapa abaixo representa essa relação como não confirmada.

## 2. Diagrama de arquitetura e dependências

```mermaid
flowchart TD
  subgraph INPUT[Entrada e estrutura do pacote]
    PKG[CARIN.PACKAGE\nleitura do contêiner CAR]
    IM[CARIN.INSTALLMANIFEST\ncomponentes, versões, FileKey, Encoding, paths]
    PM[CARIN.PATCHMANIFEST\ncompatibilidade e metadados de patch]
    SM[CARIN.SIGNEDMANIFEST\nmanifesto assinado]
    PKG --> IM
    PKG --> PM
    PKG --> SM
  end
  subgraph TRUST[Confiança e integridade]
    CMS[CMS / PKCS#7\nassinatura e cadeia]
    OCSP[OCSP stapled\nvalidação e cache local]
    HASH[SHA-256 / tamanho / FileKey]
    SM --> CMS
    PKG --> OCSP
  end
  subgraph CONTROL[Controle de instalação]
    IM --> REPO[CARIN.REPOSITORY\níndice, lookup e cache]
    PM --> UPD[CARIN.UPDATER\nplanejamento por arquivo]
    REPO --> UPD
    REPO --> META[Metadados e estado\ninstallNext / flags / versões]
    META <--> REPO
  end
  subgraph CONTENT[Materialização de conteúdo]
    UPD -->|arquivo completo| DEC[CARCD.DECODER / leitura]
    UPD -->|base + diff| PATCH[CARIN.PATCH\nBSDIFF43 Endsley]
    PATCH --> HASH
    DEC --> HASH
    HASH --> STORE[CARIN.STORAGE\nBCARENCF / blocos / persistência]
    STORE --> REPO
  end
  subgraph TRANSPORT[Transporte genérico observado]
    HTTP[OpenSSL OSSL_HTTP / BIO / proxy]
  end
  HTTP -.->|vínculo com Repository não provado| REPO
  HTTP -.->|finalidade específica dos wrappers não confirmada| OCSP
```

**Leitura do diagrama:** as setas contínuas representam fluxo funcional sustentado por chamadas, dados ou validações observadas. As setas tracejadas representam apenas uma possível relação arquitetural que ainda não foi provada.

## 3. Inventário dos módulos e responsabilidades

| Domínio | Responsabilidade observada | Entradas / saídas principais | Evidência e confiança |
|---|---|---|---|
| `CARIN.PACKAGE` | Abre o contêiner CAR e expõe manifestos/segmentos para validação e leitura. | Segmentos do pacote → objetos/bytes de manifesto. | Funções de leitura chamadas no caminho de pacote; alta para o papel geral. |
| `CARIN.INSTALLMANIFEST` | Descreve produto, componente, versão, arquivos, FileKey, Encoding, FileHash, FileSize, FileIntent, Options e InstallPath. | CSV/manifesto → registros tipados. | Esquema CSV registrado em `FUN_1401ed020`; validações de colunas; alta. |
| `CARIN.PATCHMANIFEST` | Descreve patches e compatibilidade de produto/componente/versão. | Manifesto de patch → metadados para seleção. | Leitura em `FUN_1401d1760`; compatibilidade em `FUN_1401d1d00`; alta. |
| Assinatura / CMS | Verifica assinatura detached do manifesto e cadeia de certificados. | Bytes do manifesto + CMS/certificados → resultado de confiança. | 3/3 manifestos I.1 verificados; alta para esses artefatos. |
| OCSP | Processa resposta stapled e mantém respostas locais associadas a certificado. | Resposta OCSP → validação/arquivo local `/ocsp/...json`. | `FUN_1401feb40`, `FUN_1401fde40`, `FUN_14020b6d0`, `FUN_14020e1d0`; alta para tratamento local. |
| `CARIN.REPOSITORY` | Mantém índice de componentes, procura versões, carrega manifests sob demanda e persiste metadados/cache. | ID + versão → registro/manifesto/conteúdo. | Funções abaixo; alta para o fluxo local. |
| `CARIN.UPDATER` | Percorre arquivos desejados e decide entre conteúdo integral e patch. | Estado local + metadados do pacote → plano/materialização. | `FUN_1401feb40` → `FUN_14022f0f0`; alta. |
| `CARIN.PATCH` | Aplica patch binário Endsley BSDIFF43 sobre uma base. | Base + stream BSDIFF43 → arquivo-alvo. | `FUN_1402fd3e0`; 1.477 patches aplicados e verificados independentemente; alta. |
| `CARCD.DECODER` | Decodifica/descomprime conteúdos CAR antes da verificação/uso. | Bytes codificados + metadados Encoding → bytes decodificados. | Namespace e caminho de decodificação observados; detalhes internos parciais. |
| `CARIN.STORAGE` | Lê/grava conteúdo e metadados; organiza armazenamento em blocos e chaves. | Conteúdo/metadata → representação BCARENCF/Storage. | `FUN_140329620`, leitores virtuais e validações; média/alta conforme rotina. |
| Integridade / identidade | Confere hash, tamanho, encoding e coerência FileKey/StorageKey. | Bytes + metadados → aceitação/erro. | `FUN_140231010`, `FUN_140232a50`, SHA-256 helpers; alta para checks, fórmula completa da chave ainda parcial. |
| HTTP/TLS genérico | Implementa cliente HTTP OpenSSL, proxy CONNECT e BIO. | Configuração HTTP/TLS → operação genérica de transporte. | `OSSL_HTTP_*`, `FUN_140470c10` e wrappers; alta para existência, baixa/não provada para vínculo CARIN. |

## 4. Catálogo de funções e papel no fluxo

### 4.1 Pacote, manifestos e confiança

| Função / símbolo | Papel observado |
|---|---|
| `FUN_1401d2c20` | Caminho de abertura/leitura do pacote; associado ao fluxo que consome manifestos. |
| `FUN_1401d0930` | Lê e valida `CARIN.INSTALLMANIFEST` do pacote. |
| `FUN_1401d1760` | Lê e valida `CARIN.PATCHMANIFEST`. |
| `FUN_1401d1d00` | Verifica compatibilidade de produto, componente e versão do patch. |
| `FUN_1401dc930` | Trata `CARIN.SIGNEDMANIFEST` e a assinatura. |
| `FUN_1401dbf10` | Verifica estado/resultado da assinatura; mensagens distinguem ausência, falha e ausência de verificador configurado. Não prova desativação global. |
| `FUN_1401ed020` | Registra o esquema CSV de `CARIN.INSTALLMANIFEST`. |
| `FUN_1401ee010` | Verifica coerência de colunas FileKey/EncodedSize e Encoding. |
| `FUN_1407550b0` | Parser genérico de manifesto CSV usado em mais de um caminho. |

### 4.2 Repository e cache

| Função | Papel observado |
|---|---|
| `FUN_1401feb40` | Orquestra atualização do Repository: trata OCSP stapled, obtém/valida Install Manifest e encaminha processamento de arquivos. |
| `FUN_1401fcd50` | Valida/incorpora Install Manifest e metadados. |
| `FUN_140202b40` | Ponto de consulta do InstallManager/Repository; delega lookup e retorna estados de erro como not found/bad manifest/system error em seus caminhos chamadores. |
| `FUN_1402029f0` | Consulta estruturas/conteúdo já armazenados por chave. |
| `FUN_140208940` | Lookup de componente; procura registros em memória e realiza carregamento sob demanda quando necessário. |
| `FUN_140207930` | Lê bytes via interface virtual de storage, cria MemoryBuffer/istream, decodifica e valida identidade/versão do manifesto. |
| `FUN_14020abe0` | Monta caminho local `/component/{component}/{version}/...json`; não é URL HTTP. |
| `FUN_14020a050` | Serializa/persiste metadados do registro de componente. |
| `FUN_140207200` | Enumera metadados de arquivos do componente. |
| `FUN_14020c220` | Procura/atualiza marca `installNext` por identidade/versão e persiste. |
| `FUN_14020c540` | Reconcilia registros/versões, altera estado/flags e persiste. Valores em `record+0xc0` incluem 1, 2 e 3; rótulos semânticos não confirmados. |
| `FUN_14020d490`, `FUN_14020d720`, `FUN_14020dc40` | Atualizam flags/atributos em registros correspondentes; semântica exata de todos os bits ainda não nomeada. |
| `FUN_14020b6d0`, `FUN_14020e1d0` | Persistência e verificação de respostas OCSP locais. |

### 4.3 Updater, patch, decoder e storage

| Função / símbolo | Papel observado |
|---|---|
| `FUN_14022f0f0` | Percorre arquivos e escolhe conteúdo integral ou caminho de diff quando há base compatível. |
| `FUN_140231820` | Localiza base e diff, aplica patch e encaminha resultado para verificação. |
| `FUN_1402fd3e0` | Implementa aplicação Endsley BSDIFF43. |
| `FUN_140231010` | Valida dados decodificados associados à FileKey e compara hash esperado/calculado. |
| `FUN_140232a50` | Valida hash, chave, encoding, tamanho e coerência FileHash/FileKey após encoding. |
| `FUN_140329620` | Rotina relevante da camada de storage/BCARENCF. |
| `FUN_1403c4ec0`, `FUN_1403c6de0`, `FUN_1403c57b0` | Etapas de inicialização, atualização e finalização SHA-256. |

### 4.4 Transporte

| Função / símbolo | Papel observado | Limite |
|---|---|---|
| `FUN_1404eba30` | `OSSL_HTTP_get`. | Não provado como transporte do Repository. |
| `FUN_1404eb730` | `OSSL_HTTP_exchange`. | Infraestrutura HTTP genérica. |
| `FUN_1404ec3e0` | `OSSL_HTTP_open`. | Não prova endpoint de atualização. |
| `FUN_1404ec8e0` | Proxy CONNECT; inclui suporte a cabeçalhos e autenticação Basic. | Existência não implica uso pelo updater. |
| `FUN_1404ed200` | Coordena abertura, exchange e encerramento HTTP. | Finalidade de alto nível não confirmada. |
| `FUN_140470c10` | Prepara opções/limites e chama `OSSL_HTTP_get`. | Chamado por wrappers separados do caminho Repository conhecido. |
| `FUN_14046ecf0`, `FUN_14046f690` | Wrappers/callers de `FUN_140470c10`. | Sem cadeia demonstrada até `FUN_1401feb40`/`FUN_140202b40`. |

## 5. Fluxos de ponta a ponta

### A. Leitura e validação do pacote
1. O leitor CARIN abre o contêiner e identifica segmentos/manifests.
2. `CARIN.INSTALLMANIFEST` e `CARIN.PATCHMANIFEST` são lidos e interpretados pelo parser CSV tipado.
3. `CARIN.SIGNEDMANIFEST`/CMS é verificado; respostas OCSP stapled são tratadas quando presentes.
4. Os registros resultantes alimentam o Repository e o plano de instalação.

### B. Consulta e cache de componente
1. O chamador (`InstallManager`/`Installer`) consulta o contexto por `FUN_140202b40` ou `FUN_140208940`.
2. `FUN_140208940` procura primeiro o índice em memória: coleção de registros no intervalo `[obj+0x1b8, obj+0x1c0)`, stride `0x180`.
3. Se o manifesto não está materializado/carregado, localiza a entrada auxiliar e chama `FUN_140207930`.
4. `FUN_140207930` lê pela interface virtual de storage (`obj+0x140`, método virtual `+8`), constrói buffer/stream, decodifica e confere ID/versão.
5. O registro é associado ao índice e metadados são serializados por `FUN_14020a050`.

### C. Reconciliação e atualização
1. `FUN_1401feb40` trata o estado da resposta OCSP stapled e obtém o Install Manifest.
2. `FUN_1401fcd50` valida/incorpora o manifesto.
3. `FUN_14020c220` e `FUN_14020c540` atualizam marcadores/estados e persistem mudanças; funções `FUN_14020d...` tratam flags auxiliares.
4. `FUN_14022f0f0` percorre arquivos e decide entre arquivo completo e diff.
5. No caminho de diff: `FUN_140231820` → `FUN_1402fd3e0` → `FUN_140232a50`.
6. Conteúdo aprovado segue para o caminho de storage/decoder.

### D. Integridade do conteúdo
- Hash SHA-256 e tamanho são conferidos em pontos distintos do fluxo.
- FileKey não é simplesmente FileHash: o tipo é `bsl::vector<BloombergLP::cars::StorageKey>`; os 4.350 registros têm FileKey de 64 caracteres hex, mas nenhuma FileKey coincide literalmente com FileHash.
- `FUN_140232a50` emite a mensagem `file key mismatch after encoding file hash`, sustentando verificação de coerência entre hash, encoding e chave. A fórmula completa da StorageKey ainda não deve ser declarada fechada.

## 6. Dependências internas e externas

| Dependência | Consumida por | Papel | Situação |
|---|---|---|---|
| Parser CSV (`FUN_1407550b0`) | Package, Repository e manifestos | Desserialização de manifests. | Confirmada. |
| OpenSSL CMS/X.509 | Verificação de manifesto e cadeia | Confiança/assinatura. | Validada nos três manifestos I.1 examinados. |
| OCSP | Package/Repository | Estado de revogação e cache local. | Tratamento local confirmado; origem remota não confirmada. |
| SHA-256 helpers | Patch, decoder/storage, validação | Integridade. | Confirmada. |
| CARCD decoder | Storage/content reader | Decodificação do conteúdo codificado. | Caminho observado; detalhes internos parciais. |
| Filesystem/streams | Repository e Storage | Persistência de manifestos, metadados e conteúdo. | Confirmada. |
| BZIP2 | BSDIFF43 | Descompressão do stream de controle/dados do patch. | Validada nos 1.477 patches. |
| OpenSSL HTTP/BIO/proxy | Wrappers HTTP genéricos | Transporte HTTP/TLS. | Presença confirmada; vínculo ao Repository não provado. |
| Configuração externa/outro módulo | Possível origem de host/URL | Pode fornecer endpoint/configuração em runtime. | Hipótese aberta; sem evidência conclusiva neste EXE. |

## 7. Evidências quantitativas consolidadas

- 3/3 manifestos I.1: CMS/PKCS#7 e cadeia verificados no relatório correspondente.
- C.1: 3 segmentos, 2.554 registros e 9.508 blocos validados; reprodução do encoder byte-idêntica em 2.554/2.554 blobs.
- P.1/D.1: 1.477 diffs identificados; **1.477/1.477 patches BSDIFF43 aplicados independentemente**, com tamanho e SHA-256 finais correspondentes; 0 falhas e 0 bases ausentes; 218.784.257 bytes reconstruídos.
- FileKey: 4.350 linhas de manifesto, 4.026 chaves distintas, 151 grupos repetidos; os 151 grupos repetidos têm metadados de payload idênticos.
- OCSP: 3 respostas analisadas no relatório de validação.

Esses números descrevem os artefatos examinados e os validadores documentados, não o universo completo de componentes/versões do produto.

## 8. Matriz de certeza

**Comprovado / validado**
- Estrutura geral dos manifestos e parser CSV do Install Manifest.
- Verificação CMS dos três manifestos I.1 examinados.
- Índice/cache local de componentes e carregamento sob demanda de manifestos.
- Persistência de metadados e reconciliação de estados/flags (sem nomes semânticos para todos os enums/flags).
- Seleção de full/diff e implementação Endsley BSDIFF43.
- Aplicação independente dos 1.477 patches e conferência de tamanho/hash.
- Presença de OpenSSL HTTP/TLS e wrappers genéricos.

**Parcial / exige confirmação**
- Semântica nominal de `record+0xc0` e flags auxiliares.
- Fórmula completa e derivação da StorageKey/FileKey.
- Detalhes de todos os caminhos internos do CARCD decoder e storage.
- Ordem dinâmica de cache hit/miss, falha e recuperação.

**Não demonstrado**
- Chamada do Repository/Updater para os wrappers HTTP identificados.
- Hostname, porta, URL de atualização e origem definitiva da configuração remota.
- Que este executável contenha toda a camada de rede do Terminal.
- Qualquer acesso a serviços/dados Bloomberg em tempo real.

## 9. Pendências técnicas objetivas

1. Obter binário autorizado do módulo que efetivamente fornece/popula o Repository, se estiver fora de `car_component3.exe`.
2. Identificar as tabelas/callbacks que referenciam `FUN_14046ecf0` e `FUN_14046f690`, sem assumir que sejam do updater.
3. Recuperar tipos/símbolos ou evidência adicional para rotular os estados e flags de `FUN_14020c540`/`FUN_14020d...`.
4. Fechar a fórmula StorageKey em `FUN_140232a50` e helpers, com testes independentes de vetores conhecidos.
5. Executar testes dinâmicos somente em ambiente próprio/autorizado e com fixtures locais; não apontar para serviços Bloomberg nem contornar autenticação/licenças.

## 10. Limites de escopo

Este mapa cobre o `car_component3.exe` e artefatos CARIN presentes no dossiê. Não representa o Terminal Bloomberg inteiro, seu backend, protocolos privados ou serviços de mercado. A análise estrutural não concede licença, autenticação nem autorização para redistribuir conteúdo proprietário. O terminal independente deve usar código próprio e fontes financeiras públicas ou contratadas/autorizadas.

## 11. Fontes internas do dossiê

- `CARIN_COMPONENT_ARCHITECTURE_MAP_2026-12-15.md`
- `CARIN_REPOSITORY_CACHE_UPDATE_FLOW_CLOSED_2026-12-15.md`
- `CARIN_manifest_signature_and_storage_findings_2026-12-15.md`
- `investigacao_manifesto_rede_car_component3_FECHAMENTO.md`
- `ETAPA_8_REPO_HTTP_TLS_CONCLUSAO.md`
- `CARIN_Repository_Core_Ghidra.txt`
- `CARIN_Repository_Update_Orchestrator_Ghidra.txt`
- `CARIN_Repository_Deep_Disassembly_Ghidra.txt`
- `CARIN_BSDIFF43_APPLICATION_REPORT_2026-12-15.md`


## 11. Atualização — inicialização do Repository e armazenamento local (15/12/2026)

Esta seção acrescenta evidências identificadas após a primeira versão do mapa. Ela não altera as conclusões anteriores sobre a camada HTTP/TLS.

| Função | Responsabilidade observada | Confiança / limite |
|---|---|---|
| `FUN_1401c3250` | Obtém a pasta comum de dados do Windows. | Alta para a operação observada. |
| `FUN_1401c3200` | Acrescenta `ContentArchive` ao caminho-base. | Alta. |
| `FUN_140163720` | Configura a camada de armazenamento em disco. | Alta para configuração do storage. |
| `FUN_1401fff10` | Cria o objeto Repository. | Alta. |
| `FUN_1402032d0` | Inicializa o conteúdo/estado do Repository. | Alta para a inicialização observada. |
| `FUN_14018d490` | `Installer::installWithManifest`; chama `FUN_140208940` e `FUN_1402029f0` no fluxo de instalação. | Alta para as chamadas observadas; não demonstra transporte remoto. |

**Destino local confirmado:** `%ProgramData%\BLP\ContentArchive`. Esse caminho representa o arquivo local de conteúdo; não é endpoint de rede.

**Fluxo de inicialização atualizado:** Windows Common AppData → `ContentArchive` → configuração do disk storage (`FUN_140163720`) → criação do Repository (`FUN_1401fff10`) → inicialização (`FUN_1402032d0`) → consultas/carregamento de manifestos e conteúdo.

`FUN_14018d490` conecta o caminho de instalação às consultas de componente e conteúdo (`FUN_140208940`, `FUN_1402029f0`). Isso reforça a integração local Installer/Repository, mas não fecha a ligação Repository → OpenSSL HTTP.


## 12. Correção final da camada OpenSSL HTTP — etapa 8 (16/12/2026)

- `FUN_14046ecf0` e `FUN_14046f690` são adaptadores internos OpenSSL no contexto de operações de certificados/CRL; não são clientes HTTP do Repository CARIN.
- Encaminham para `FUN_140470c10` → `OSSL_HTTP_get`; os dois caminhos usam configurações e limites de resposta diferentes (100 KB e 32 MB).
- As referências aparentes em `1409a14b0` e `1409a154c` são metadados PE `.pdata`, não chamadas executáveis. Nenhum call site executável foi encontrado para esses wrappers em `car_component3.exe`.
- URL recebida como argumento; OpenSSL extrai host/porta; padrões 80/443. Nenhum host, IP ou endpoint Bloomberg de produção confirmado.
- Não há ligação Repository → wrappers HTTP demonstrada. O binário de updater/launcher separado está ausente e não faz parte do fechamento deste componente.

**Etapa 8: concluída no escopo disponível.** Esta conclusão é referência para a etapa 10; não repetir a análise de rede de `car_component3.exe`.

---

# Resumo de progresso CARIN

Arquivo de origem: 04_CARIN_ARMAZENAMENTO/CARIN_PROGRESS_SUMMARY_2026-12-15.md

# Estado do trabalho CARIN — 15/12/2026

## Validado diretamente nesta sessão

- C.1: 3 segmentos, 2554 registros, 2551 FileKeys únicos, 3 duplicatas físicas, 9508 blocos; limites de segmento exatos; zero erros.
- BCARENCF: 2.554 ocorrências de blobs mapeadas pelos manifestos; 9.508 blocos validados; zero falhas.
- FileKey: SHA-256 do prefixo de metadados BCARENCF completo (cabeçalho fixo + tabela de blocos), conferido contra os manifestos.
- Codec Z: ZLIB, level 9, wbits 15, memLevel 8, estratégia padrão.
- Encoder: 2554/2554 blobs idênticos byte a byte; 9508 blocos; zero falhas.
- SOTR: 4013 FileHashes únicos; 4013 arquivos encontrados; 0 ausentes; 0 divergências.
- P.1/D.1: 3 manifests e 3 segmentos; 1477 patches; hashes Diff, BaseKey, Base e Target conferidos; 1477 streams BZIP2 decodificados; aplicação independente 1477/1477, zero falhas/bases ausentes, hashes e tamanhos finais corretos.
- P.1 CMS: 3/3 assinaturas verificadas com cadeia do sistema.
- O.1: 3 respostas OCSP; 3 status GOOD; 3 assinaturas válidas; 3 cadeias do responder válidas.
- I.1 CMS: 3/3 assinaturas e cadeias validadas no relatório anterior.

## Arquivos principais

- `parse_validate_c1_segments.py` — parser C.1.
- `test_carin_encoder_reproduction.py` — encoder reproduzido byte a byte.
- `validate_embedded_carin_blobs.py` — validação dos blobs.
- `verify_sotr_reconstruction.py` — verificação dos arquivos SOTR.
- `validate_p1_d1_segments.py` — parser/validador dos índices e patches.
- `validate_p1_cms_signatures.py` — verificação CMS dos P.1.
- `validate_ocsp_segments.py` — parser/verificador O.1 OCSP.
- `CARIN_revalidation_and_ghidra_review_2026-12-15.md` — relatório técnico consolidado.

## Pendências

1. Investigar a relação entre o transporte HTTP/TLS genérico e o Repository; a cadeia de chamadas ainda não foi demonstrada.
2. Revisar atributos de timestamp CMS, se necessário para o escopo.
3. Refinar a semântica dos estados/flags e a derivação completa da StorageKey.
4. A arquitetura funcional do núcleo CARIN está consolidada em `CARIN_MAPA_COMPLETO_ARQUITETURA_COMPONENTES_2026-12-15.md`; a arquitetura da interface/aplicação completa é outro escopo.

Nenhum executável foi iniciado. Os números acima são resultados de testes com os arquivos reais no Drive, não estimativas.

## Mapa completo de arquitetura — concluído em 15/12/2026

- `CARIN_MAPA_COMPLETO_ARQUITETURA_COMPONENTES_2026-12-15.md`: diagrama de módulos, catálogo de funções, dependências, fluxos e matriz de certeza.
- `CARIN_MAPA_COMPLETO_ARQUITETURA_COMPONENTES_2026-12-15.json`: resumo estruturado.
- Limite central: HTTP/TLS está presente, mas sua ligação ao Repository não foi comprovada.


## Atualização final — integração Repository e início da Etapa 10
- Acrescentadas ao mapa as funções `FUN_1401c3250`, `FUN_1401c3200`, `FUN_140163720`, `FUN_1401fff10`, `FUN_1402032d0` e `FUN_14018d490`.
- Caminho local confirmado: `%ProgramData%\BLP\ContentArchive`.
- Criada a arquitetura v0.1 do terminal independente em `08_TERMINAL_INDEPENDENTE/`.
- Etapa 10 está iniciada no nível de arquitetura; nenhum MVP foi declarado implementado.

---

# Revalidação e revisão Ghidra CARIN

Arquivo de origem: 04_CARIN_ARMAZENAMENTO/CARIN_revalidation_and_ghidra_review_2026-12-15.md

# CARIN — revalidação independente e revisão de pseudocódigo

Data: 2026-12-15
Ambiente: runtime Colab conectado, sessão `bloomberg-resume`; Drive montado em `/content/drive/MyDrive`.

## Revalidação executada nesta sessão

O manifesto `CAR_manifest_1.csv` foi lido excluindo apenas linhas de metadados iniciadas por `;;`. O diretório `/content/recon/sotr` contém arquivos nomeados pelo `FileHash`. Foi recalculado SHA-256 em streaming e comparado com o `FileHash` e `FileSize` do manifesto para cada entrada.

Resultado observado:
- Linhas de manifesto: 4.332.
- FileHash únicos: 4.013.
- Arquivos reconstruídos localizados: 4.013.
- Comparações de linhas do manifesto: 4.332.
- Arquivos ausentes: 0.
- Divergências de hash ou tamanho: 0.

O resultado está registrado em `CARIN_SOTR_revalidation_2026-12-15.json` e pode ser reproduzido com `verify_sotr_reconstruction.py`.

## Revisão das funções Ghidra

### `FUN_140212e50` — comprovado pelo pseudocódigo
É um helper genérico de leitura delimitada: verifica se `(posição relativa + tamanho)` cabe na janela disponível, chama seek para `base + posição` e lê a quantidade solicitada. **Não é, por si só, o parser C.1.**

### `FUN_14032a580` — comprovado pelo pseudocódigo
Analisa uma especificação textual iniciada por `enc:` e separa pares chave/valor. Reconhece codecs `Z`, `L` e `4` (além de modo sem codec explícito); a rotina contém validação de parâmetros numéricos. Para `Z`, o pseudocódigo mostra defaults numéricos 9 e 15 para parâmetros associados ao codec. A associação exata desses dois parâmetros com nível/janela precisa ser confirmada pelos nomes das chaves/constantes e helpers.

### `FUN_140326370` e `FUN_1403255e0` — comprovado pelo pseudocódigo
Pertencem a `CARCD.DECODER`. `FUN_1403255e0` percorre uma tabela de registros de 0x34 (52) bytes e chama `FUN_140325830` para processar cada bloco; depois escreve os blocos na saída. `FUN_140326370` lê/prepara a entrada do decoder e itera o processamento de blocos, com checagens de truncamento e erros de leitura. Isso confirma um decoder em blocos, mas não basta isoladamente para afirmar todos os detalhes do codec.

### `FUN_140329620`, `FUN_140328390` e `FUN_140328b20` — comprovado pelo pseudocódigo
`FUN_140329620` serializa o prefixo `BCARENCF`: magic de 8 bytes, versão, 3 bytes reservados, campos de 32 bits big-endian e registros de 42 bytes. O tamanho do prefixo de metadados é calculado como `32 + 42 * block_count`. Cada registro serializa dois campos de 32 bits, 32 bytes de digest, um identificador de codec (`P`, `Z`, `L` ou `4`) e um byte reservado. A função atualiza o contexto SHA-256 com os bytes serializados e finaliza o digest. `FUN_140328b20` retorna esse digest de 32 bytes quando o estado de codificação foi concluído.

Consequência: a hipótese tecnicamente mais consistente é que o FileKey corresponde ao SHA-256 do **prefixo de metadados BCARENCF completo** (cabeçalho fixo + tabela de blocos), não somente dos primeiros 32 bytes do cabeçalho. A comparação feita em `FUN_140232a50` é compatível com essa interpretação.

### `FUN_140232a50` — comprovado pelo pseudocódigo
Valida a presença de FileHash, FileKey e Encoding. Calcula SHA-256 dos bytes de conteúdo recebidos e compara com o hash esperado. Depois cria o encoder a partir da especificação `enc:`, codifica o conteúdo, recupera o digest de 32 bytes do estado BCARENCF e compara com a FileKey esperada. Também valida o tamanho final. Isso demonstra que FileHash e FileKey são campos distintos e que a FileKey é validada sobre a representação codificada/metadata.

### `FUN_140230c90` — comprovado pelo pseudocódigo
É uma rotina de recuperação no `CARIN.UPDATER`: consulta primeiro um caminho de pacote/cache e, dependendo do resultado, consulta o armazenamento. Os retornos e mensagens de erro distinguem conteúdo indisponível, falha de obtenção e falha de leitura.

### `FUN_1401d47e0` — comprovado pelo pseudocódigo
No `CARIN.PACKAGE`, percorre entradas de arquivo, consulta uma estrutura indexada por chave, lê os bytes codificados por `FUN_140212e50`, passa o conteúdo por `FUN_1403255e0` e calcula SHA-256 do arquivo reconstruído, comparando-o com o hash esperado.

### `FUN_1401d00c0` — interpretação corrigida / ainda em classificação
A função está no fluxo de `CARIN.PACKAGE` e contém mensagens explícitas de manifesto de patches e segmento de dados diff. Ela lê uma contagem de registros, limita o máximo a `0x400000`, calcula `count * 14`, lê registros compactos e relaciona prefixos de chave com entradas do manifesto de patches. É fortemente associada ao índice do segmento de diff/patch; não deve ser rotulada como parser C.1 sem uma confirmação adicional do chamador e do marcador de segmento.

### `FUN_1401d0930` e `FUN_1401d1760`
Carregam e validam, respectivamente, manifesto de instalação e manifesto de patches no fluxo `CARIN.PACKAGE`. A validação do manifesto precede o processamento do conteúdo.

## Classificação das conclusões

**Comprovado pelo código:** leitura delimitada; parser de especificação `enc:`; decoder em blocos; serialização BCARENCF com prefixo de metadados de `32 + 42N`; atualização SHA-256 sobre os bytes serializados; validação separada de FileHash/FileKey; lookup por chave e validação do hash do conteúdo final.

**Testado com arquivos reais nesta sessão:** 4.013 arquivos únicos localizados; 4.332 comparações de manifesto; 100% dos SHA-256 e tamanhos conferidos.

**Ainda pendente:** concluir a análise do segmento D.1 e de seus patches; decodificar O.1 e confirmar ou descartar a hipótese OCSP; revisar assinaturas e a associação de transporte HTTP/TLS ao fluxo de Repository. O parser C.1, a relação índice/conteúdo e o encoder Z foram agora validados diretamente no pacote real.

## Artefatos

- `verify_sotr_reconstruction.py` — verificador reprodutível de hashes e tamanhos.
- `inspect_bcarencf_metadata.py` — inspetor read-only do prefixo BCARENCF; nomes dos campos não interpretados permanecem neutros.
- `ghidra_function_extracts_reviewed/` — extrações dos pseudocódigos examinados.
- `CARIN_SOTR_revalidation_2026-12-15.json` — resultado da revalidação.

Nenhum executável foi iniciado e nenhum controle de autenticação/licenciamento foi alterado.


## Validação direta dos blobs dentro de `blpinst.exe`

Foi feita uma varredura read-only do instalador, procurando o magic `BCARENCF`. Dos 2.557 padrões encontrados, 2.554 ocorrências passaram a validação estrutural e foram relacionadas a FileKeys existentes nos manifestos. Três candidatos foram descartados por não satisfazerem versão/layout/limites. As 2.554 ocorrências válidas cobriram 2.551 FileKeys distintos (três conteúdos aparecem duplicados fisicamente).

Em todas as 2.554 ocorrências válidas foram verificados: SHA-256 do prefixo de metadados contra FileKey; cada digest SHA-256 de bloco sobre os bytes codificados; descompressão ZLIB; tamanho de cada bloco; tamanho final; EncodedSize; e FileHash final contra o manifesto. Resultado: **9.508 blocos verificados, zero falhas**. Relatório completo: `CARIN_embedded_blob_full_validation_2026-12-15.json`.

Um exemplo independente é `wintrv/webview/chrome_200_percent.pak`: 5 blocos, 1.190.415 bytes codificados, 1.232.934 bytes decodificados. Os cinco digests dos blocos conferem, os cinco blocos descomprimem para os tamanhos indicados, o FileKey calculado do prefixo de 242 bytes coincide com o manifesto e o SHA-256 final coincide com FileHash.

### Correção da estrutura BCARENCF

A leitura de `FUN_140326940` confirma o layout: `file_size` (offset 12), `block_count` (16), `hdrPrefixSize` (20), campo de formato `0x20` (24) e `hdrDataEnd`/tamanho codificado (28), todos big-endian. Cada registro serializado de 42 bytes contém `uncompressed_block_size` (u32), `encoded_offset` (u32), SHA-256 dos bytes codificados (32 bytes), caractere ASCII do codec (`P`, `Z`, `L` ou `4`) e byte reservado. Os offsets são crescentes; o fim do bloco é o offset do próximo registro ou `hdrDataEnd` para o último.

`FUN_1403259c0` valida o SHA-256 do bloco codificado e, no ramo `Z`, chama `inflateInit`/`inflate`; `FUN_140328610` usa `deflateInit2`/`deflate` para codificar. `FUN_140326940` mapeia `P` para cópia, `Z` para ZLIB, `L` para LZMA e `4` para LZ4. O ramo encoder reporta explicitamente que LZ4 não é suportado.

**Observação sobre duplicatas:** três FileKeys têm duas ocorrências físicas no instalador, correspondendo a arquivos de licença repetidos em caminhos `wintrv/licenses/` e `DAPI/`.


## Parser C.1 implementado e validado

O script `parse_validate_c1_segments.py` localiza automaticamente os segmentos C.1 pelo cabeçalho `u64 BE tamanho total + u8 taglen + tag C.1`, lê a contagem `u32 BE`, interpreta cada registro de 14 bytes (`FileKey[0:10] + EncodedSize u32 BE`), resolve o prefixo no manifesto, segue os blobs em sequência e valida BCARENCF, FileKey, hashes de blocos, ZLIB, FileSize, EncodedSize e FileHash.

Execução contra `blpinst.exe` e os três manifestos: 3 segmentos encontrados; 2.554 registros; 2.554 registros validados; 2.551 FileKeys únicos; 3 ocorrências duplicadas; 9.508 blocos validados; três finais de segmento exatamente iguais aos limites calculados; zero erros. Resultado completo em `CARIN_C1_full_parser_validation_2026-12-15.json`.


## Encoder independente — reprodução byte a byte

Foi implementado `test_carin_encoder_reproduction.py`. Para cada registro C.1, o script decodifica os blocos Z, redivide o conteúdo em blocos de 256 KiB, aplica `zlib.compressobj(level=9, method=DEFLATED, wbits=15, memLevel=8, strategy=Z_DEFAULT_STRATEGY)`, reconstrói o cabeçalho e a tabela BCARENCF e compara o blob completo com os bytes originais.

Resultado medido: **2.554/2.554 blobs idênticos byte a byte; 9.508/9.508 blocos verificados; zero falhas**. O tamanho de bloco observado é 262.144 bytes (256 KiB) para os blocos completos; o último bloco de cada arquivo contém o restante. O teste confirma os parâmetros do encoder no conjunto real, não apenas em um exemplo. Relatório: `CARIN_encoder_byte_reproduction_2026-12-15.json`.

## Estado atualizado das cinco pendências centrais

| Ponto | Estado após testes desta sessão |
|---|---|
| Parser C.1 | Implementado e validado nos 3 segmentos / 2.554 registros |
| StorageKey / FileKey | SHA-256 do prefixo de metadados BCARENCF completo, validado contra manifestos |
| Codec Z | ZLIB; nível 9, janela 15, memLevel 8 e estratégia padrão reproduzem os dados |
| Extração | 4.013 arquivos SOTR já reconstruídos e conferidos; 2.554 blobs C.1 decodificados e testados |
| SHA-256 e relação índice/conteúdo | 9.508 blocos e 2.554 blobs validados; 4.332 comparações de manifesto sem divergência |

D.1/P.1/O.1, assinaturas/rede e o mapeamento da interface Bloomberg permanecem como frentes separadas; não estão incluídos como concluídos por estes testes.


## P.1 / D.1 — índice e blobs de patches validados

Foram encontrados 3 segmentos P.1 válidos e 3 segmentos D.1 válidos: 1.473 patches SOTR, 3 TBBC e 1 UMGR (1.477 no total). Os três P.1 descomprimem como CSV com colunas `Target`, `TargetSize`, `Base`, `BaseSize`, `BaseKey`, `BaseEncodedSize`, `Diff` e `DiffSize`.

O D.1 usa a mesma tabela compacta de 14 bytes: prefixo de 10 bytes do SHA-256 do blob Diff + tamanho codificado u32 BE; os blobs seguem sequencialmente. Foram confirmados 1.477/1.477 hashes Diff, prefixos e tamanhos. Todos começam com `ENDSLEY/BSDIFF43`; o tamanho-alvo no cabeçalho little-endian coincide com `TargetSize`. Todos os 1.477 fluxos BZIP2 foram descomprimidos com sucesso, totalizando 243,212,489 bytes. Os campos `Target`/`TargetSize` e `BaseKey`/`Base`/`BaseSize`/`BaseEncodedSize` correspondem aos registros I.1: 1.477/1.477. Zero erros.

Os três segmentos P.1 e D.1 têm contagens correspondentes: 1.473, 3 e 1. O script reproduzível é `validate_p1_d1_segments.py`; resultado em `CARIN_D1_P1_validation_2026-12-15.json`.

## Assinaturas CMS de P.1

As três assinaturas CMS destacadas nos manifestos P.1 foram verificadas com OpenSSL, usando o conteúdo exato do manifesto após remover somente a linha `;; signature = ...` e validando a cadeia contra o repositório de certificados do sistema. Resultado: **3/3 CMS Verification successful**. Script: `validate_p1_cms_signatures.py`; resultado em `CARIN_P1_CMS_signature_validation_2026-12-15.json`. Os três manifestos I.1 também constam como CMS e cadeia validados no relatório anterior `CARIN_manifest_signature_verification.json`.

## O.1 — OCSP confirmado

Os três segmentos O.1 válidos contêm respostas OCSP DER. Todas indicam `SUCCESSFUL` e `GOOD` para o certificado de assinatura Bloomberg LP identificado pelo serial `0x6ed96c7c1aac9028bad6df42f71cd33`. As três assinaturas das respostas foram verificadas com o certificado responder embutido e as três cadeias do certificado responder foram validadas contra o trust store do sistema. Os períodos `thisUpdate`/`nextUpdate` são históricos (as janelas terminaram entre maio e outubro de 2026); portanto, isso valida o estado registrado no pacote, não o status atual do certificado em dezembro de 2026. Script: `validate_ocsp_segments.py`; resultado em `CARIN_O1_OCSP_validation_2026-12-15.json`.

## Pendências reais restantes

1. Reconstruir e testar o algoritmo que aplica os patches `ENDSLEY/BSDIFF43` aos arquivos base. Os índices, hashes, tamanhos, cabeçalhos e streams BZIP2 já foram validados; a aplicação binária do patch ainda não foi reimplementada nesta sessão.
2. Revisar separadamente eventuais atributos de carimbo de tempo CMS.
3. Confirmar a relação do transporte HTTP/TLS com o fluxo Repository; ainda não há prova de endpoint ou sequência de rede.
4. Continuar o inventário da aplicação/arquitetura dos módulos de interface; isso não é coberto pela validação de CARIN.

---

# Conclusão Repository ↔ HTTP/TLS

Arquivo de origem: 08_REDE_CANDIDATOS/ETAPA_8_REPO_HTTP_TLS_CONCLUSAO.md

# Etapa 8 — rastreamento Repository ↔ HTTP/TLS
Data: 2026-12-15
Binário: car_component3.exe
SHA-256: 39ca11785df6b6821a748b45402f49b67a5d62f30ee1e50f6fb6534554ddbda7
Método: análise estática no projeto Ghidra existente; nenhum binário foi executado.

## 1. Resultado principal

Não foi encontrada uma cadeia de chamadas estática que conecte Repository::getManifest / InstallManager::getInstallManifest ao cliente HTTP OpenSSL neste binário. O código CARIN analisado trabalha com estruturas locais, buffers de memória, streams e arquivos do repositório. O cliente HTTP OpenSSL está presente, mas os chamadores observados pertencem a outra cadeia interna; a ligação funcional com o fluxo CARIN não está demonstrada.

Isso corrige a hipótese anterior de que OSSL_HTTP_get poderia ser o transporte direto de Repository::getManifest.

## 2. Localização do Content Archive — nova evidência

A cadeia de inicialização do repositório local foi identificada:

1. FUN_1401c3250 chama SHGetFolderPathW com CSIDL 0x23 (CSIDL_COMMON_APPDATA) e combina o caminho com BLP.
2. FUN_1401c3200 acrescenta o diretório ContentArchive.
3. FUN_140163720 configura DiskStorage por FUN_140316440 e cria o objeto Repository por FUN_1401fff10.
4. FUN_1401fff10 cria a instância BloombergLP::carin::Repository por FUN_1401f66e0 e inicializa o conteúdo por FUN_1402032d0.
5. FUN_140154920 executa FUN_140163720 durante a inicialização do InstallManager.

O caminho-base comprovado por essa sequência é:
%ProgramData%\BLP\ContentArchive

A abertura/criação de diretórios é feita pela camada DiskStorage, identificada pelo caminho-fonte cars_diskstorage.cpp em FUN_140316440. Isso é evidência de armazenamento local, não de endpoint remoto.

## 3. Caminho local do Repository confirmado

### Consulta do manifesto
- FUN_14018d490 (Installer::installWithManifest) chama:
  - FUN_140208940: procura o componente no contexto CARIN.REPOSITORY e, quando necessário, chama FUN_140207930.
  - FUN_1402029f0: consulta estruturas já armazenadas usando a chave do componente.
- FUN_14018f430 e FUN_1401b36d0 também chamam FUN_140208940 e FUN_1402029f0.
- FUN_140165210 (InstallManager::getInstallManifest) chama FUN_140202b40, que consulta o estado/cache do InstallManager.
- FUN_140163d70 repete o fluxo de consulta do InstallManager para criar a janela de instalação.
- FUN_14020d340 traduz códigos de retorno em estados como e_NOT_FOUND, e_BAD_MANIFEST e e_SYSTEM_ERROR.

### Leitura e parsing
- FUN_140207930 cria um BloombergLP::carin::MemoryBuffer, envolve os bytes em std::istream, processa o conteúdo e chama FUN_1407550b0 no caminho de interpretação do manifesto.
- FUN_140208940 localiza registros do componente no Repository e chama FUN_140207930 quando precisa materializar/validar a entrada.
- FUN_1407550b0 é identificado pela string CSVMANIFEST e pelo caminho-fonte uicf_csvmanifestbase.cpp; mensagens incluem CSV manifest header fields rejected e CSV manifest header rejected.
- A evidência sustenta leitura/parsing local de dados do Repository; não demonstra requisição de rede nessas funções.

## 4. OCSP e arquivos locais do Repository

- FUN_1401feb40 verifica se o pacote contém uma resposta OCSP stapled, valida a resposta e trata casos de resposta ausente, já presente ou inválida.
- FUN_1401fde40 processa/verifica a resposta OCSP e chama FUN_14020b6d0.
- FUN_14020b6d0 constrói um caminho sob /ocsp/, com nome derivado do identificador do certificado e sufixo _resp_<n>.json. Também verifica colisões e cria diretórios para o caminho.
- FUN_14020e1d0 verifica respostas OCSP armazenadas, incluindo ausência de resposta, ausência de horário de atualização e resposta obsoleta.
- O Repository possui persistência local de respostas OCSP em arquivos JSON. Isso não prova que esses arquivos sejam baixados por OSSL_HTTP_get; a origem pode ser pacote/artefato já recebido ou outro componente.

## 5. Infraestrutura HTTP/TLS OpenSSL observada

- FUN_1404eba30: OSSL_HTTP_get.
- FUN_1404eb730: OSSL_HTTP_exchange.
- FUN_1404ec3e0: OSSL_HTTP_open.
- FUN_1404ec8e0: OSSL_HTTP_proxy_connect, com suporte a CONNECT, Proxy-Connection e autenticação Basic.
- FUN_1404ed200: coordena abertura, envio/exchange e encerramento.
- FUN_140470c10 chama FUN_1404eba30.
- Chamadores diretos observados de FUN_140470c10: FUN_14046ecf0 e FUN_14046f690.
- Não foi encontrada ligação desses wrappers com FUN_14018d490, FUN_14018f430, FUN_1401b36d0, FUN_140208940, FUN_1402029f0 ou FUN_140165210 no grafo de chamadas examinado.
- FUN_1404ec8e0 não apresentou chamador direto no grafo de referências; pode ser alcançada por callbacks/BIO ou outra forma indireta.

## 6. Limites importantes

- O Ghidra reporta zero funções externas importadas para o programa deste projeto; a enumeração de imports não permitiu identificar uma API de transporte de alto nível. Isso não significa ausência de rede: parte do OpenSSL é código estático e há chamadas indiretas/ordinais.
- O uso de HTTP pode pertencer a uma rotina interna do OpenSSL, possivelmente relacionada a validação/OCSP, mas a finalidade dos wrappers FUN_14046ecf0 e FUN_14046f690 ainda não foi confirmada.
- Não há hostname Bloomberg, endpoint de produção ou porta específica comprovados.
- O dossiê 01_BINARIO_ANALISADO contém somente car_component3.exe (10.297.344 bytes). Logo, a camada de rede do aplicativo Terminal completo pode residir em outro executável/DLL que não está neste conjunto.
- Não confundir suporte genérico a proxy/HTTP do OpenSSL com prova de que o atualizador CARIN usa esse transporte.
- Não inferir credenciais, tokens, certificados privados ou dados sensíveis.

## 7. Próximas ações

1. Fechar o fluxo de origem/população do Repository neste componente: rastrear quem chama os métodos de inserção/registro e de onde recebe os bytes do pacote CARIN.
2. Identificar a finalidade de FUN_14046ecf0 e FUN_14046f690 por meio das tabelas/callbacks que apontam para elas.
3. Para avançar da infraestrutura deste instalador para a rede do Terminal, será necessário um binário adicional do componente de rede/atualização (EXE ou DLL) e seu contexto de origem. Não é necessário reenviar o material já presente no dossiê.

## 8. Artefatos gerados
- ghidra_repository_http_bridge_2026-12-15.txt: relatório Ghidra completo, incluindo funções-alvo, chamadores, grafo reverso e strings/imports relevantes.
- BloombergRepoHttpBridge.java: script Ghidra usado para reproduzir a extração.
- ETAPA_8_REPO_HTTP_TLS_CONCLUSAO.md: este resumo técnico.


## 9. Atualização de rastreamento — 2026-12-15 (correção de referências)

A análise aprofundada confirmou que FUN_14046ecf0 e FUN_14046f690 são wrappers que encaminham a URL recebida no primeiro argumento para FUN_140470c10, que chama OSSL_HTTP_get. Os wrappers diferem pelo ponteiro de configuração retornado por FUN_1404d1300 (DAT_1407f15d0) ou FUN_1404710f0 (DAT_1407e88c0). FUN_140470c10 usa buffer 0x400 e limites de resposta 0x19000 ou 0x2000000. O parser OSSL_HTTP_get extrai host/porta da URL e aplica 80/443 como padrões.

Correção: as referências 1409a14b0 e 1409a154c pertencem à seção PE .pdata, não são chamadores executáveis. A verificação de seção e referências confirmou que não há call site executável identificado para FUN_14046ecf0/FUN_14046f690 neste binário. Referências de dados para OSSL_HTTP_get em .rdata/.pdata também não são chamadas adicionais.

Nenhum host, IP, domínio Bloomberg ou porta de produção foi comprovado. As strings de URL/CONNECT/proxy pertencem ao OpenSSL genérico. O inventário do dossiê contém car_component3.exe, cópias do mesmo componente e embedded_setup_VALIDATED.exe; não contém EXE/DLL do updater/launcher.

Ver ETAPA_8_RASTREAMENTO_WRAPPERS_HTTP_E_LIMITES_2026-12-15.md para a conclusão detalhada e scripts de reprodução.


## 10. Fechamento final da etapa 8 — correção de escopo (16/12/2026)

`FUN_14046ecf0` e `FUN_14046f690` são adaptadores internos OpenSSL usados no contexto de operações de certificados/CRL; não foram identificados como clientes de rede do Repository CARIN. Ambos encaminham para `FUN_140470c10` → `OSSL_HTTP_get`, com configurações/limites distintos (100 KB e 32 MB). As referências que pareciam chamadores são metadados PE `.pdata`; nenhum call site executável foi encontrado neste componente.

A URL chega como argumento; host e porta são analisados pelo OpenSSL, com padrões HTTP 80 e HTTPS 443. Nenhum host/IP/endpoint Bloomberg de produção foi comprovado. Não há cadeia Repository → wrappers HTTP demonstrada. O EXE/DLL de updater/launcher separado não está no dossiê e não integra o fechamento de `car_component3.exe`.

**Status:** Etapa 8 concluída no escopo disponível. Não repetir esta investigação durante a etapa 10.

---

# Status de implementação ATLAS

Arquivo de origem: 08_TERMINAL_INDEPENDENTE/ETAPA_10_STATUS_2026-12-16.md

# Etapa 10 — status do terminal independente

Data de referência: 15/12/2026 (horário local Brasil; arquivos/execuções podem registrar UTC em 16/12).
Projeto: ATLAS — Independent Financial Workstation
Estado geral: **EM DESENVOLVIMENTO — MVP funcional e testado**

## Entregue
- API FastAPI v0.3.0 com SQLite local e migração compatível.
- Workstation React + TypeScript + Vite, responsiva, com bundle de produção servido pelo FastAPI.
- Navegação: Overview, Markets, Macro & Rates, Economic Calendar, Companies, Watchlists, Data Sources e Search.
- BCB SGS OData: validação de metadados, busca de séries e consulta de observações históricas; séries 432 e 433 já verificadas em consultas anteriores; séries 432 e 433 consultadas ao vivo; a série 432 retornou 15 observações no recorte 01–15/12/2026 e a série 433 retornou 11 observações mensais, com último registro em novembro/2026.
- Catálogo local de empresas, filtro por país e identificadores por jurisdição.
- Watchlist salva no navegador.
- Banco com registro de provedores, empresas, identificadores, instrumentos, calendário, execuções de ingestão, metadados de séries, observações e linhagem.
- Ingestão persistente idempotente, hash SHA-256, URL de origem e timestamp; gate exige licença aprovada e provedor habilitado.
- Estados vazios explícitos: nenhuma cotação, notícia, empresa ou evento fictício. Arquivos EXE/APK/scripts importados nunca são executados automaticamente.

## Validação
- Backend: **14/14 testes aprovados**.
- Frontend: `npm run build` concluído; Vite transformou 2.226 módulos e gerou bundle de produção.
- Smoke test HTTP: `/`, `/api/v1/health`, `/api/v1/providers`, `/api/v1/companies`, SGS OData, catálogo e assets da interface respondem.
- BCB SGS OData: série 432 — Meta Selic, ativa, periodicidade diária; 15 observações entre 01 e 15/12/2026, com 13,75 nos últimos registros retornados; catálogo pesquisável ao vivo.
- Ingestão persistente: testes simulados verificam 403 enquanto provedor não aprovado, upsert sem duplicação e linhagem SHA-256. Não foi persistido dado real do BCB, pois a fonte segue desabilitada.

## Próximas entregas
1. Revisar licença/termos do conjunto BCB e atribuição antes de habilitar persistência real.
2. Mapear unidades/definições do catálogo SGS.
3. Integrar calendário econômico global com fontes oficiais e cobertura documentada.
4. Ampliar conectores oficiais de empresas e identificadores por país.
5. Integrar cotações e histórico de mercado com licença compatível.
6. Autenticação, perfis, alertas, scheduler, CI, hardening e empacotamento Windows.

## Limites
Este é um MVP navegável e testado, não um terminal financeiro completo. Não possui feed em tempo real, cobertura global integral, notícias nem grafo societário conectado. Não usa serviços privados Bloomberg, credenciais ou dados proprietários.

## Solicitação de aplicativo Windows EXE — 16/12/2026
- A interface passa a ter shell desktop nativo preparado (pywebview/Edge WebView2), com FastAPI local e SQLite em `%LOCALAPPDATA%\ATLAS`.
- PyInstaller spec, script Inno Setup e GitHub Actions `windows-latest` foram criados.
- Código Python validado; 14/14 testes backend continuam aprovados.
- O EXE/instalador ainda NÃO foi gerado: runtime Colab atual é Linux x86_64 e não contém toolchain Windows. É necessário executar o workflow em runner Windows.
- Relatório: `ATLAS_DESKTOP_EXE_BUILD_2026-12-16.md`.


## Consolidação do quebra-cabeça de engenharia reversa — 16/12/2026
- Criado independent-terminal/docs/REVERSE_ENGINEERING_TO_ATLAS_INTEGRATION_MAP_2026-12-16.md e JSON equivalente.
- Mapeadas as peças Package/Manifest, CMS/OCSP, Repository/cache, updater full-vs-diff, BSDIFF43, decoder, storage, hash/lineage e HTTP/TLS para os módulos independentes do ATLAS.
- Regra importante: car_component3.exe é um componente de instalação/armazenamento; não revela as funções financeiras do Terminal. Não inferir cotações, notícias, gráficos ou endpoints com base nele.
- Workflow Windows alinhado ao shell existente desktop/main.py + desktop/ATLAS.spec (pywebview/Edge WebView2); o artefato final do workflow será ATLAS-Windows-x64.zip, contendo ATLAS.exe e dependências.
- O executável ainda depende da execução real do workflow em runner Windows; não foi declarado como compilado.

---

# Implementação ATLAS v0.4

Arquivo de origem: 08_TERMINAL_INDEPENDENTE/ETAPA_10_IMPLEMENTACAO_TERMINAL_v0.4_2026-12-16.md

# Etapa 10 — incremento de entrega v0.4 (16/12/2026)

## Resultado
A etapa 10 agora possui um MVP local navegável e testado: ATLAS — Independent Financial Workstation. A etapa 10 como terminal financeiro completo continua em desenvolvimento.

## Entregas verificadas
- Interface React + TypeScript + Vite; bundle de produção em `independent-terminal/apps/web/dist/`.
- FastAPI + SQLite local; UI servida pelo próprio backend.
- Navegação para Overview, Markets, Macro & Rates, Economic Calendar, Companies, Watchlists, Data Sources e Search.
- Adaptador BCB SGS OData oficial, somente leitura: valida metadados no catálogo, consulta valores por período e preserva URL/origem e horário de coleta.
- Consulta real em 16/12/2026: série 432 (Meta Selic), 349 observações em 01/01–15/12/2026; último registro retornado em 15/12/2026 = 13,75. Série 433 (IPCA), 11 observações no mesmo intervalo; último registro retornado em 01/11/2026 = 0,36. A ausência de registro de dezembro não foi preenchida artificialmente.
- Busca real do catálogo BCB por “selic”: 5 resultados no limite solicitado, incluindo códigos 11, 432 e 1178.
- Smoke test HTTP isolado: `/`, `/api/v1/health`, `/api/v1/providers`, `/api/v1/companies`, `/api/v1/calendar`, asset JS, rota da série 432, rota da série 433 e catálogo responderam HTTP 200.
- Testes backend: 14/14 aprovados.
- Build frontend: 2.226 módulos transformados; bundle de produção 252.320 bytes. `npm ci` sem vulnerabilidades reportadas pelo npm audit.
- Scripts de inicialização Windows/Linux, exemplo de ambiente, Dockerfile e Compose adicionados. Docker não foi testado porque o executável Docker não está instalado no runtime.

## Integridade e governança
- Nenhum preço de ação, notícia, calendário econômico ou perfil empresarial fictício foi semeado. Catálogos vazios são apresentados como vazios.
- A série BCB é read-through: não é gravada automaticamente como histórico. O cadastro de provedor permanece desabilitado para ingestão persistente até revisão formal dos termos/licença e finalidade de uso.
- Nenhum endpoint privado, credencial, código ou dado proprietário Bloomberg foi reutilizado.
- Importações de EXE/APK/scripts permanecem passivas; não há execução automática.

## Limites que mantêm a etapa 10 em desenvolvimento
Ainda faltam autenticação/RBAC, ingestão persistente agendada, feed de cotações (tempo real/atrasado) com licença adequada, cobertura global do calendário, conectores de registros empresariais, grafo societário, notícias, alertas, auditoria operacional ampliada, testes de implantação Docker e empacotamento/instalador Windows.

## Como executar
- Windows: `scripts\run_windows.bat`
- Linux/macOS: `bash scripts/run_linux.sh`
- Docker: `docker compose up --build` (configuração adicionada, ainda não validada no runtime atual)
- Endereço local: `http://127.0.0.1:8000`; documentação API: `/docs`.

## Referência herdada da etapa 8
A análise de rede de `car_component3.exe` está fechada no escopo disponível. `FUN_14046ecf0`/`FUN_14046f690` são adaptadores internos OpenSSL de certificados/CRL, sem call sites executáveis identificados e sem ligação comprovada ao Repository. Não repetir essa investigação nesta etapa. Ver `08_REDE_CANDIDATOS/ETAPA_8_RASTREAMENTO_WRAPPERS_HTTP_E_LIMITES_2026-12-15.md`.

---

# Relatório de build Windows ATLAS

Arquivo de origem: 08_TERMINAL_INDEPENDENTE/ATLAS_DESKTOP_EXE_BUILD_2026-12-16.md

# ATLAS Desktop Windows EXE — preparação de build (16/12/2026)

## Mudança solicitada
A entrega alvo passa a ser um aplicativo Windows `.exe`, com janela nativa própria (WebView2/Edge), em vez de exigir navegador aberto. O frontend React atual é empacotado dentro do aplicativo; a API FastAPI roda localmente em segundo plano e o SQLite do usuário fica em `%LOCALAPPDATA%\ATLAS\terminal.db`.

## Arquivos preparados
- `independent-terminal/desktop/main.py`: shell desktop, inicia API local e abre janela nativa.
- `independent-terminal/desktop/ATLAS.spec`: configuração PyInstaller onedir.
- `independent-terminal/desktop/ATLAS-Setup.iss`: script Inno Setup para gerar instalador.
- `independent-terminal/desktop/requirements-windows.txt`: dependências do empacotador.
- `independent-terminal/.github/workflows/build-windows-exe.yml`: workflow que compila em `windows-latest`, publica artefatos portátil e instalador.
- API ajustada para localizar o bundle frontend quando congelada pelo PyInstaller.

## Validações realizadas no Colab
- Sintaxe Python dos arquivos desktop/API: aprovada.
- Backend: 14/14 testes aprovados.
- Bundle web de produção existente e incluído no pacote.
- Configuração de workflow e scripts presentes.

## Limite técnico importante
O runtime Colab conectado é Linux x86_64. PyInstaller não gera um `.exe` Windows a partir deste ambiente Linux; a compilação precisa rodar em Windows. Por isso, **o arquivo `.exe` ainda não foi gerado**. O workflow foi preparado para compilar em um runner Windows do GitHub Actions, mas precisa estar dentro de um repositório GitHub e ser executado. Não afirmar que existe um instalador até o artefato ser produzido e validado.

## Como gerar o EXE
1. Enviar a pasta `independent-terminal` para um repositório GitHub.
2. Executar Actions → Build ATLAS Windows EXE → Run workflow.
3. Baixar `ATLAS-Windows-x64-Portable` ou `ATLAS-Windows-x64-Setup` dos artefatos da execução.

O instalador cria atalhos no Menu Iniciar e na área de trabalho. Windows 10/11 com Microsoft Edge WebView2 Runtime é necessário.

