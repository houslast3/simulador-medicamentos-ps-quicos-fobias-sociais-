# Simulador Neural — Modelo Psicológico 5.x / 6.0

Simulador biofísico e psicológico em GPU (PyTorch), destinado à triagem virtual de compostos e combinações em modelos de circuitos relacionados à ansiedade social. O README do projeto descreve variáveis como CORT, 5-HT, OXT e DA, além de variáveis psicológicas operacionalizadas (Fake Self, Hipersocial e Evitação), combinações via Hill/Bliss e cenários de 1 milhão a 86 bilhões de neurônios usando voxels e processamento em blocos.

## Componentes principais

- [`codigo/main.py`](https://github.com/houslast3/simulador-medicamentos-ps-quicos-fobias-sociais-/blob/main/codigo/main.py): CLI da simulação.
- [`codigo/engine_gpu.py`](https://github.com/houslast3/simulador-medicamentos-ps-quicos-fobias-sociais-/blob/main/codigo/engine_gpu.py) e `codigo/engine_social.py`: engines de simulação.
- `codigo/drug_interface.py`, `codigo/params*.py` e `codigo/modelo_v6_unificado.py`: perfis de compostos, parâmetros e modelo unificado.
- [`scripts/`](https://github.com/houslast3/simulador-medicamentos-ps-quicos-fobias-sociais-/tree/main/scripts): scripts de validação, rankings e relatórios.
- [`resultados/`](https://github.com/houslast3/simulador-medicamentos-ps-quicos-fobias-sociais-/tree/main/resultados): relatórios HTML e dados de resultados já gerados.

## Instalação e execução

Na raiz do clone, instale os pacotes descritos pelo README do projeto:

```bash
python -m pip install torch numpy matplotlib
```

A GPU NVIDIA/CUDA é recomendada; o README informa que a CPU pode ser usada com um número menor de voxels. Exemplo de execução:

```bash
python codigo/main.py --neurons 10000000 --voxels 5000 --seconds 2 --drug placebo
```

Outros exemplos documentados incluem `--drug anti_abeta_anticorpo` e perfis `custom`; os argumentos disponíveis estão descritos no README upstream e na função `parse_args()` de `codigo/main.py`. Para executar scripts de análise, use `python scripts/<nome>.py` a partir da raiz. O README do projeto fornece o comando `python codigo/main.py ...`, mas a CLI importa `usnica_gpu.*`; os arquivos do diretório `codigo/` publicados aparecem como módulos irmãos e não como essa pasta de pacote. Portanto, embora o comando esteja documentado upstream, a inicialização não está confirmada pela estrutura publicada e pode exigir ajustar o caminho de importação. Os relatórios existentes podem ser abertos no navegador, por exemplo `resultados/web_100_ate3_todos_criterios/index.html`.

## Limitações

Os resultados são saídas de modelos e triagem computacional, não evidência clínica ou recomendação de uso de medicamentos. O custo de memória e tempo depende da quantidade de neurônios, voxels, tamanho de bloco e hardware; o próprio projeto recomenda reduzir voxels para execução em CPU.

## Imagens

![Dos perfis de compostos ao modelo unificado e aos relatórios.](figuras/diagrama-arquitetura.svg)

Dos perfis de compostos ao modelo unificado e aos relatórios.

Diagrama construído a partir do código; a simulação em GPU não foi executada nesta revisão.
