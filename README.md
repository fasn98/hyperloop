# Tubo a vácuo: estudo técnico

Estudo de viabilidade técnica de um trem maglev em tubo a vácuo (inspirado no livro *Hyperloop – The Discovery*). Aqui fica só a parte técnica. Política e enredo ficam no livro e no filme.

## Conclusões até agora (07/12/2026)
- Trem por gravidade em corda profunda (NY–Londres, 600 km de profundidade): inviável (calor, pressão, perfuração).
- Tubo raso a vácuo com motores lineares: fisicamente possível. NY–Londres em ~56 min a 0,2 g.
- Custo de referência real: túnel imerso de Fehmarnbelt, ~US$ 445 mi/km. Meta do projeto: ~US$ 45 mi/km (10 vezes menos).
- O otimizador do tubo flutuante ancorado chega a ~US$ 79 mi/km com premissas conservadoras. Cabos e âncoras são o maior custo.
- Veículo padrão (3,5 m × 44 m, alumínio): 185 lugares, ~31,7 t vazio, ~52,7 t cheio, ~US$ 556 por passageiro (NY–Londres).

## Conteúdo
| Pasta | O quê |
| --- | --- |
| `onshape/veiculo_tubo_vacuo.fs` | Feature do Onshape (FeatureScript): veículo paramétrico, peso vazio e cheio, lugares, custo por passageiro para os 8 melhores tubos. **Ainda não testado no Onshape.** |
| `onshape/conferencia_replica.js` | Réplica analítica das mesmas fórmulas (`node onshape/conferencia_replica.js`). |
| `simulador/` | Simulador de viagem, energia, custos e rede mundial (página HTML + `model.js`). |
| `otimizador/` | Otimizador do custo por km do tubo submarino (página HTML + `model.js`). |

## Como usar o FeatureScript
1. No Onshape, crie uma Feature Studio.
2. Mantenha as duas primeiras linhas geradas (`FeatureScript ...;` e `import(...)`) e cole o arquivo embaixo.
3. Num Part Studio, adicione a feature "Veículo tubo a vácuo". Os resultados aparecem no painel da feature e nas variáveis `#massaVazia_kg`, `#massaCheia_kg`, `#lugares` e `#custoPorPassageiro_USD`.

## Próximos passos
1. Testar e ajustar o FeatureScript no Onshape (API ou interface).
2. Estudo do ambiente oceânico: ondas, correntes, vibração causada pelas correntes e esforço dinâmico nos cabos.
3. Trocar as hipóteses marcadas [H] e * por dados de fornecedores (maglev por metro, âncoras, fibra HMPE).

## Links
- Estudo de viabilidade: https://claude.ai/artifact/DZWXysLiiJ1FKHV7QzFCCE
- Simulador: https://claude.ai/artifact/V5w5v2quAZV2sYyzvCsfrb
- Otimizador: https://claude.ai/artifact/H2jLThU5BAzdJymfrsohxZ
