# Arquitetura de GPUs Modernas: Microarquitetura, Motores de Ray Tracing e Subsistemas de Memória AMD e Intel

## Unidades de Computação e Execução: CU vs Xe-Core

## AMD RDNA — Compute Units

* A arquitetura AMD RDNA organiza recursos de execução em **Compute Units — CUs**.
* Em gerações RDNA, múltiplas CUs podem ser agrupadas em estruturas maiores de processamento e front-end gráfico.
* Cada CU contém recursos para:
  * Execução vetorial.
  * Execução escalar.
  * Load/store.
  * Texturas.
  * Ray tracing conforme a geração.
  * Operações matriciais ou instruções especializadas conforme a microarquitetura.
* **SEMPRE diferencie CU física de Stream Processor individual.**
* **NUNCA trate quantidade de Stream Processors como medida isolada de desempenho.**
* **SEMPRE considere frequência, largura do front-end, cache, unidades de textura, ROPs, largura de memória e eficiência arquitetural.**

## Workgroups e Waves na AMD

* Workloads são organizados em **workgroups**.
* Workgroups são subdivididos em grupos menores de threads denominados **waves**.
* A GPU executa instruções sobre múltiplos elementos em paralelo.
* **SEMPRE trate wave como unidade de execução SIMD/SIMT lógica da arquitetura.**
* **NUNCA assuma que cada thread possui uma unidade física exclusiva.**
* Diferentes gerações podem utilizar tamanhos de wave distintos conforme modo e workload.
* **SEMPRE consulte a geração RDNA específica antes de assumir wave32 ou wave64 como comportamento exclusivo.**

## Stream Processors

* Stream Processors executam operações aritméticas sobre dados vetoriais ou escalares conforme o caminho interno da arquitetura.
* Operações típicas:
  * FP32.
  * INT32.
  * FP16.
  * Operações vetoriais.
* **NUNCA compare Stream Processor AMD diretamente 1:1 com CUDA Core, Execution Unit ou Xe Vector Engine de outra arquitetura.**
* **SEMPRE compare desempenho por workload, throughput, frequência, arquitetura e eficiência real.**

## Vetorização na AMD

* A GPU executa múltiplas threads em paralelo sobre unidades vetoriais.
* Instruções são emitidas para grupos de lanes.
* Divergência de fluxo reduz eficiência.
* **SEMPRE minimize branch divergence em shaders e kernels altamente paralelos.**
* **NUNCA assuma utilização de 100% das lanes em código divergente.**

## Intel Xe — Xe-Cores

* A arquitetura Intel Xe organiza execução em **Xe-Cores**.
* Xe-Cores contêm unidades vetoriais e, em gerações com suporte, mecanismos especializados para operações matriciais.
* Xe-Cores são agrupados em estruturas maiores de renderização.
* **SEMPRE diferencie Xe-Core de Render Slice, Subslice ou estruturas equivalentes da geração.**
* **NUNCA trate um Xe-Core como equivalente direto a uma CU AMD.**
* Desempenho depende de:
  * Quantidade de Xe-Cores.
  * Frequência.
  * Vector Engines.
  * XMX Engines.
  * Cache.
  * Front-end.
  * Rasterização.
  * ROPs.
  * Largura de memória.

## Render Slices e Estruturas de Agrupamento Intel

* GPUs Xe utilizam agrupamentos de recursos de renderização em estruturas hierárquicas.
* Dependendo da geração, podem existir:
  * Render Slices.
  * Sub-slices.
  * Xe-Cores.
  * Samplers.
  * Pixel back-ends.
* **SEMPRE consulte a microarquitetura específica antes de inferir quantidade física de unidades por slice.**
* **NUNCA extrapole diretamente topologia de uma geração Xe para outra.**

## Execution Units e Vector Engines

* Arquiteturas Intel anteriores utilizavam fortemente o termo **Execution Unit — EU**.
* Em arquiteturas Xe modernas, a nomenclatura evolui para estruturas como **Vector Engines** dentro dos Xe-Cores.
* Essas unidades executam:
  * FP32.
  * FP16.
  * INT.
  * Operações vetoriais.
* **SEMPRE diferencie nomenclatura histórica de EU da organização atual do Xe-Core.**
* **NUNCA compare contagem de EUs antigas diretamente com Xe-Cores sem normalização arquitetural.**

## Paralelismo Vetorial

* GPUs AMD e Intel utilizam execução massivamente paralela.
* Um conjunto de threads é agrupado para execução sobre unidades vetoriais.
* O throughput depende de:
  * Ocupação.
  * Divergência.
  * Latência de memória.
  * Registradores.
  * Cache.
  * Scheduler.
* **SEMPRE maximize ocupação sem provocar pressão excessiva de registradores.**
* **NUNCA trate ocupação máxima como sinônimo automático de desempenho máximo.**

## Processamento de Matrizes

* Operações matriciais são essenciais para:
  * IA.
  * Upscaling.
  * Reconstrução.
  * Denoising.
  * Inferência.
* **SEMPRE diferencie unidades vetoriais generalistas de unidades matriciais especializadas.**
* **NUNCA assuma que toda multiplicação matricial utiliza hardware especializado automaticamente.**

## Unidades Especializadas: Ray Tracing e IA

## AMD Ray Accelerators

* Arquiteturas RDNA com suporte a ray tracing incluem **Ray Accelerators** associados às unidades de computação.
* O hardware acelera operações críticas de ray tracing.
* Funções típicas:
  * Interseção raio-caixa.
  * Interseção raio-triângulo.
  * Travessia de estruturas de aceleração com suporte do pipeline.
* **SEMPRE trate Ray Accelerator como acelerador especializado de interseções e travessia, não como substituto completo do shader.**
* **NUNCA assuma que ray tracing elimina execução em shaders tradicionais.**

## Intel Ray Tracing Units

* GPUs Intel Xe com suporte a ray tracing possuem unidades dedicadas para acelerar operações de interseção.
* Funções típicas:
  * Traversal de BVH.
  * Interseção raio-caixa.
  * Interseção raio-triângulo.
* **SEMPRE diferencie unidades de ray tracing das unidades vetoriais do Xe-Core.**
* **NUNCA trate ray tracing como workload executado exclusivamente em XMX.**

## BVH — Bounding Volume Hierarchy

* Ray tracing moderno utiliza estruturas como **BVH** para reduzir o número de testes de interseção.
* Sem estrutura de aceleração, o custo de testar todos os triângulos seria impraticável.
* **SEMPRE trate BVH como componente central de ray tracing em tempo real.**
* **NUNCA confunda BVH com textura ou framebuffer.**

## Ray Generation, Traversal e Shading

* Pipeline conceitual:
  * Geração do raio.
  * Traversal da BVH.
  * Interseção.
  * Hit/miss.
  * Shading.
* **SEMPRE considere que o hardware especializado acelera apenas partes específicas do pipeline.**
* Shaders continuam necessários para:
  * Materiais.
  * Iluminação.
  * Reflexões.
  * Sombreamento final.

## AMD WMMA

* **WMMA — Wave Matrix Multiply-Accumulate** representa operações matriciais executadas em nível de wave em arquiteturas AMD compatíveis.
* WMMA permite acelerar multiplicação e acumulação de matrizes.
* Pode utilizar formatos de precisão reduzida conforme a geração.
* **SEMPRE trate WMMA como caminho de instruções matriciais da arquitetura, não como sinônimo universal de um bloco físico chamado "Tensor Core".**
* **NUNCA descreva WMMA AMD como equivalente físico 1:1 aos XMX Intel.**
* Aplicações típicas:
  * IA.
  * Inferência.
  * Upscaling.
  * Reconstrução.
  * Filtros matriciais.

## Intel XMX

* **XMX — Xe Matrix Extensions** são motores matriciais especializados presentes em GPUs Xe compatíveis.
* XMX acelera operações:
  * Matrix multiply.
  * Matrix accumulate.
  * Precisões reduzidas.
  * Workloads de IA.
* **SEMPRE priorize XMX para kernels matriciais suportados quando o software estiver otimizado.**
* **NUNCA assuma ganho automático se o driver ou aplicação não utilizar o caminho XMX.**

## IA e Upscaling

* Técnicas modernas podem utilizar IA para:
  * Reconstrução de imagem.
  * Upscaling.
  * Denoising.
  * Frame generation.
* **SEMPRE diferencie reconstrução espacial, temporal e baseada em IA.**
* **NUNCA classifique toda técnica de upscaling como IA.**
* O ganho depende de:
  * Hardware matricial.
  * Modelo.
  * Driver.
  * API.
  * Integração do jogo.
  * Qualidade do vetor de movimento.

## Subsistema de Memória e Barramento de Dados

## VRAM GDDR6

* GDDR6 fornece alta largura de banda para:
  * Texturas.
  * Framebuffers.
  * Buffers de vértices.
  * Dados de compute.
* A largura de banda depende de:
  * Velocidade da memória.
  * Largura do barramento.
  * Controladores de memória.
* **SEMPRE diferencie capacidade de VRAM de largura de banda.**
* **NUNCA assuma que mais GB significam maior largura de banda.**

## Barramento de Memória

* Barramentos comuns:
  * **64-bit**.
  * **96-bit**.
  * **128-bit**.
  * **192-bit**.
  * **256-bit**.
  * **320-bit** ou superiores em determinadas arquiteturas.
* **SEMPRE avalie barramento em conjunto com velocidade da GDDR6 e cache.**
* **NUNCA compare GPUs apenas pela largura do barramento externo.**

## AMD Infinity Cache

* Infinity Cache é um cache de alta capacidade integrado ao subsistema de memória em diversas GPUs RDNA.
* Objetivos:
  * Reduzir acessos à VRAM.
  * Aumentar largura de banda efetiva.
  * Reduzir consumo energético por acesso externo.
* **SEMPRE trate Infinity Cache como mitigação de tráfego externo, não como substituto da VRAM.**
* **NUNCA some capacidade de Infinity Cache à VRAM como memória disponível ao usuário.**

## Cache Hit na Infinity Cache

* Quando o dado é atendido pela Infinity Cache:
  * Evita acesso externo à GDDR6.
  * Reduz latência relativa.
  * Reduz pressão sobre o barramento.
* Quando ocorre miss:
  * O controlador busca o dado na VRAM.
* **SEMPRE considere taxa de hit dependente do workload e resolução.**

## Intel L2 Cache

* GPUs Intel modernas utilizam **L2 Cache de grande capacidade** como parte central do subsistema de memória.
* Objetivos:
  * Reduzir tráfego à GDDR6.
  * Reutilizar dados.
  * Melhorar eficiência de largura de banda.
* **SEMPRE trate L2 como componente da hierarquia, não como substituto da VRAM.**
* **NUNCA compare somente tamanho de L2 entre arquiteturas diferentes sem considerar política de cache e workload.**

## Cache e Resolução

* Resoluções maiores aumentam:
  * Tamanho de render targets.
  * Tráfego de texturas.
  * Pressão sobre VRAM.
* **SEMPRE espere menor eficiência relativa de caches pequenos em workloads com working set muito grande.**
* **NUNCA assuma taxa de hit constante em 1080p, 1440p e 4K.**

## PCI Express

* A GPU se comunica com a CPU e a memória do sistema por PCIe.
* Gerações comuns:
  * PCIe 3.0.
  * PCIe 4.0.
  * PCIe 5.0.
* **SEMPRE considere geração e quantidade de lanes.**
* **NUNCA trate PCIe x16 físico como garantia de x16 elétrico.**

## Largura de Banda PCIe

| Interface | Largura Aproximada por Direção |
|---|---:|
| **PCIe 3.0 x8** | **~7,9 GB/s** |
| **PCIe 3.0 x16** | **~15,8 GB/s** |
| **PCIe 4.0 x8** | **~15,8 GB/s** |
| **PCIe 4.0 x16** | **~31,5 GB/s** |
| **PCIe 5.0 x8** | **~31,5 GB/s** |
| **PCIe 5.0 x16** | **~63 GB/s** |

* **SEMPRE considere overhead de protocolo e comportamento real da aplicação.**
* **NUNCA trate valores teóricos como throughput garantido.**

## Resizable BAR

* **Resizable BAR — ReBAR** permite que a CPU mapeie regiões maiores da VRAM da GPU.
* Sem ReBAR, o sistema tradicionalmente trabalha com janelas menores de mapeamento.
* Com ReBAR:
  * CPU pode acessar regiões maiores da VRAM de forma mais eficiente.
  * Pode reduzir overhead em transferências e gerenciamento.
* **SEMPRE habilite ReBAR quando CPU, placa-mãe, BIOS, GPU e driver forem compatíveis.**
* **NUNCA assuma ganho positivo em todo jogo ou workload.**
* **SEMPRE valide compatibilidade e desempenho por aplicação.**

## AMD Smart Access Memory

* **Smart Access Memory — SAM** é a implementação AMD baseada em Resizable BAR no ecossistema compatível.
* **SEMPRE trate SAM como utilização de ReBAR, não como barramento físico separado.**
* **NUNCA descreva SAM como acesso sem PCIe.**
* O tráfego continua obedecendo à topologia de interconexão do sistema.

## Regra Imperativa de ReBAR

* **SEMPRE habilite Above 4G Decoding quando exigido pela plataforma.**
* **SEMPRE habilite Resizable BAR/SAM quando suportado.**
* **SEMPRE utilize BIOS e drivers atualizados.**
* **NUNCA force ReBAR em hardware sem suporte oficial.**

## VRAM Insuficiente

* Quando a VRAM é excedida, dados podem ser movimentados através do PCIe para a memória do sistema.
* Isso aumenta:
  * Latência.
  * Tráfego PCIe.
  * Stutter.
* **SEMPRE dimensione capacidade de VRAM para resolução e qualidade gráfica alvo.**
* **NUNCA trate ReBAR como solução para falta de VRAM.**

## Pipelines de Renderização e Motores de Vetorização

## Geometry Processing

* A etapa de geometria processa:
  * Vértices.
  * Transformações.
  * Tessellation quando utilizada.
  * Primitivas.
* **SEMPRE diferencie vertex processing de pixel shading.**

## Primitive Assembly

* Vértices são organizados em primitivas:
  * Triângulos.
  * Linhas.
  * Pontos.
* **SEMPRE trate triângulos como primitiva dominante em renderização 3D moderna.**

## Rasterization

* Rasterização converte primitivas em fragmentos/pixels potenciais.
* Determina cobertura na tela.
* **SEMPRE diferencie rasterização de shading.**
* **NUNCA trate rasterizer como unidade que calcula materiais completos.**

## Pixel Shading

* Pixel shaders calculam:
  * Cor.
  * Iluminação.
  * Texturas.
  * Materiais.
  * Efeitos.
* Executam sobre unidades programáveis.
* **SEMPRE considere pressão de textura, ALU e cache.**

## Texture Units

* Unidades de textura realizam:
  * Addressing.
  * Filtering.
  * Sampling.
* **SEMPRE diferencie throughput de textura de throughput de shader.**

## ROPs

* **ROPs — Render Output Units** participam das etapas finais de escrita.
* Funções típicas:
  * Color write.
  * Blending.
  * Depth.
  * Stencil.
* **SEMPRE considere ROPs em workloads limitados por pixel output.**
* **NUNCA use quantidade de ROPs isoladamente para prever FPS.**

## Compute Pipeline

* GPUs modernas também executam workloads compute fora do pipeline gráfico tradicional.
* APIs:
  * DirectCompute.
  * Vulkan Compute.
  * OpenCL.
  * SYCL.
* **SEMPRE diferencie graphics pipeline de compute dispatch.**

## Vetorização e Divergência

* Threads agrupadas executam operações semelhantes.
* Branches divergentes podem serializar caminhos.
* **SEMPRE minimize divergência em kernels críticos.**
* **NUNCA assuma throughput máximo teórico com branches altamente divergentes.**

## DirectX 12 Ultimate

* DirectX 12 Ultimate integra recursos como:
  * DirectX Raytracing.
  * Variable Rate Shading.
  * Mesh Shaders.
  * Sampler Feedback.
* **SEMPRE valide suporte por GPU, driver e sistema operacional.**
* **NUNCA assuma suporte completo apenas pela geração da GPU.**

## Vulkan

* Vulkan oferece controle explícito de:
  * Filas.
  * Sincronização.
  * Memória.
  * Pipelines.
* **SEMPRE trate Vulkan como API de baixo nível com alta responsabilidade para aplicação e driver.**
* **NUNCA espere ganho automático apenas por trocar de API.**

## Drivers AMD Proprietários

* No Windows, GPUs AMD utilizam principalmente o stack proprietário oficial da AMD.
* O driver controla:
  * Compilação de shaders.
  * Scheduling.
  * Gerenciamento de memória.
  * Recursos de ray tracing.
* **SEMPRE mantenha driver atualizado para jogos e APIs modernas.**
* **NUNCA compare arquiteturas ignorando maturidade do driver.**

## RADV

* **RADV** é o driver Vulkan open-source para GPUs AMD no ecossistema Mesa.
* É amplamente utilizado em Linux.
* O desenvolvimento ocorre no ecossistema Mesa.
* **SEMPRE diferencie RADV do driver Vulkan proprietário da AMD.**
* **NUNCA trate RADV e AMDVLK como o mesmo driver.**

## AMDVLK

* AMDVLK é outro driver Vulkan para GPUs AMD.
* Possui origem no stack AMD.
* **SEMPRE diferencie AMDVLK de RADV.**

## Drivers Intel Mesa

* No Linux, GPUs Intel utilizam drivers open-source no ecossistema Mesa.
* Para Vulkan, implementações Intel utilizam drivers como **ANV** nas plataformas suportadas.
* Para OpenGL, o stack Mesa fornece implementações correspondentes.
* **SEMPRE considere versão do kernel, Mesa e firmware em GPUs Intel Linux.**
* **NUNCA avalie somente hardware sem considerar maturidade do software.**

## Drivers Intel no Windows

* Intel fornece drivers proprietários/oficiais para GPUs Arc e integradas.
* **SEMPRE mantenha drivers atualizados em GPUs Arc devido à evolução contínua do compilador e otimizações.**

## Eficiência de Driver

* O driver influencia:
  * Shader compilation.
  * Pipeline cache.
  * Memory allocation.
  * Queue scheduling.
  * ReBAR.
  * Ray tracing.
* **SEMPRE diferencie capacidade teórica do hardware de desempenho entregue pelo driver.**
* **NUNCA assuma que duas GPUs com throughput teórico semelhante entregarão desempenho idêntico.**

## Shader Compilation

* Shaders em APIs modernas são compilados para ISA específica da GPU.
* O driver ou compilador realiza:
  * Scheduling.
  * Register allocation.
  * Vetorização.
  * Otimizações.
* **SEMPRE considere qualidade do compilador como parte do desempenho real.**
* **NUNCA trate shader source como código executado diretamente pelo hardware.**

## Pipeline State Objects

* DX12 e Vulkan utilizam objetos de pipeline pré-configurados.
* Compilação inadequada pode causar:
  * Stutter.
  * Latência.
* **SEMPRE utilize pipeline caches quando suportado.**
* **NUNCA confunda shader compilation stutter com falta de potência bruta da GPU.**

## Regras de Comparação AMD vs Intel

* **SEMPRE compare GPUs da mesma faixa de potência e mercado.**
* **SEMPRE compare FPS, frametime, ray tracing, eficiência, VRAM e driver.**
* **SEMPRE diferencie desempenho raster de desempenho ray tracing.**
* **SEMPRE diferencie throughput matricial de desempenho real de upscaling.**
* **NUNCA compare CU AMD diretamente com Xe-Core Intel em proporção 1:1.**
* **NUNCA compare Stream Processor diretamente com Vector Engine Intel em proporção 1:1.**
* **NUNCA compare somente TFLOPS.**

## Regra de Diagnóstico de Gargalo

* **1. Verifique utilização da GPU.**
* **2. Verifique clock.**
* **3. Verifique limite de potência.**
* **4. Verifique temperatura.**
* **5. Verifique uso de VRAM.**
* **6. Verifique largura de barramento e cache.**
* **7. Verifique PCIe e ReBAR.**
* **8. Verifique driver.**
* **9. Verifique API.**
* **10. Verifique shader compilation e frametime.**
* **11. Verifique limite de CPU.**
* **12. NUNCA atribua baixo FPS exclusivamente à GPU sem medir o pipeline completo.**

## Matriz de Decisão para IA

| Situação | Classificação |
|---|---|
| AMD CU com Ray Accelerator | **EXECUÇÃO + RT ESPECIALIZADO** |
| Intel Xe-Core com RT Unit | **EXECUÇÃO + RT ESPECIALIZADO** |
| AMD WMMA em workload matricial | **ACELERAÇÃO MATRICIAL QUANDO SUPORTADA** |
| Intel XMX em workload matricial | **ACELERAÇÃO MATRICIAL ESPECIALIZADA** |
| Infinity Cache com alta taxa de hit | **REDUÇÃO DE TRÁFEGO À VRAM** |
| L2 Intel com alta taxa de hit | **REDUÇÃO DE TRÁFEGO À VRAM** |
| VRAM insuficiente | **POSSÍVEL STUTTER E PAGING VIA PCIe** |
| ReBAR desativado em plataforma compatível | **OTIMIZAÇÃO RECOMENDADA** |
| GPU PCIe x8 em slot x4 | **LIMITAÇÃO DE INTERFACE** |
| Driver antigo | **RISCO DE PERDA DE DESEMPENHO/COMPATIBILIDADE** |
| Vulkan/DX12 com shader compilation stutter | **GARGALO DE SOFTWARE/PIPELINE** |
| Alta divergência de shaders | **BAIXA EFICIÊNCIA DE EXECUÇÃO VETORIAL** |

## Regra de Validação Final

* **SEMPRE diferencie CU, Stream Processor, Xe-Core e Vector Engine.**
* **SEMPRE diferencie ray tracing hardware de shader compute.**
* **SEMPRE diferencie WMMA AMD de XMX Intel.**
* **SEMPRE diferencie cache interno de VRAM.**
* **SEMPRE verifique largura PCIe e ReBAR.**
* **SEMPRE considere driver e API como parte da arquitetura efetiva do sistema.**
* **SEMPRE avalie frametime além de FPS médio.**
* **NUNCA assuma que especificações de silício isoladas determinam desempenho final.**
