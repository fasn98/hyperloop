# Veículo tubo a vácuo — Onshape × réplica

Documento Onshape (privado, abre só na sua conta):
https://cad.onshape.com/documents/e0f0175cf50ddee8c6309f94/w/32e250b5a3812a77842be5f9/e/2bc04e86619e44cb5be1ef46

Tudo foi feito pela REST API do Onshape (`cad.onshape.com/api/v10`), com Basic auth (chaves de API).
Os endpoints usados constam da especificação oficial (`/api/openapi`):
`createDocument`, `createFeatureStudio`, `getFeatureStudioContents`, `updateFeatureStudioContents`,
`getFeatureStudioSpecs`, `createPartStudio`, `addPartStudioFeature` e `evalFeatureScript`.

Os valores foram lidos com `evalFeatureScript`, por `getVariable(context, ...)` das variáveis que a
feature cria. Parâmetros: os padrões da própria feature, trocando só o layout e o projeto do tubo.

## Resultado final (com a correção do cone interno)

| Layout | Tubo | Lugares (Onshape / réplica) | Vazio kg | Cheio kg | US$/pax |
|---|---|---|---|---|---|
| ECONOMICA | T1 | 185 / 185 | 31684 / 31684 | 52724 / 52724 | 556 / 556 |
| ECONOMICA | T8 | 185 / 185 | 31684 / 31684 | 52724 / 52724 | 585 / 585 |
| MISTA | T1 | 169 / 169 | 31812 / 31812 | 51252 / 51252 | 608 / 608 |
| MISTA | T8 | 169 / 169 | 31812 / 31812 | 51252 / 51252 | 640 / 640 |
| PREMIUM | T1 | 60 / 60 | 31634 / 31634 | 40174 / 40174 | 1706 / 1706 |
| PREMIUM | T8 | 60 / 60 | 31634 / 31634 | 40174 / 40174 | 1795 / 1795 |

Diferença: 0 em todos os casos, nos valores arredondados que a feature publica.
Part Studios no documento: "ECONOMICA T1 (corrigido)" … "PREMIUM T8 (corrigido)".

## Primeira rodada (antes da correção)

| Layout | Tubo | Vazio kg (Onshape / réplica) | Dif. | Cheio kg | Dif. | US$/pax |
|---|---|---|---|---|---|---|
| ECONOMICA | T1 | 31997 / 31684 | +0,99 % | 53037 / 52724 | +0,59 % | 556 / 556 |
| ECONOMICA | T8 | 31997 / 31684 | +0,99 % | 53037 / 52724 | +0,59 % | 585 / 585 |
| MISTA | T1 | 32125 / 31812 | +0,98 % | 51565 / 51252 | +0,61 % | 608 / 608 |
| MISTA | T8 | 32125 / 31812 | +0,98 % | 51565 / 51252 | +0,61 % | 640 / 640 |
| PREMIUM | T1 | 31947 / 31634 | +0,99 % | 40487 / 40174 | +0,78 % | 1706 / 1706 |
| PREMIUM | T8 | 31947 / 31634 | +0,99 % | 40487 / 40174 | +0,78 % | 1796 / 1795 |

Nenhuma diferença passou de 2 %, mas a causa foi investigada assim mesmo. Os Part Studios
"ECONOMICA T1" … "PREMIUM T8" (sem "corrigido") e "Veiculo - padrao" guardam essa versão.

**Causa: os +313 kg.** Medi o volume de cada peça no Onshape (`evVolume`) e comparei com a réplica:

| Peça | Onshape, m³ | Réplica, m³ |
|---|---|---|
| Casco cilíndrico | 2,370973 | 2,370973 |
| Cavernas (61 anéis) | 0,208992 | 0,208992 |
| Piso | 2,994606 | 2,994606 |
| Cada nariz | **0,212182** | **0,154178** |

A diferença nos dois narizes, 2 × 0,058004 m³ × 2700 kg/m³, dá 313 kg. Isso é exatamente a
diferença de massa vazia, e também a da cheia, porque a carga é a mesma.

O cone interno de cada nariz estava apenas **deslocado** 1 cm para dentro do cilindro, sem
aumentar o raio da base. Com isso, no plano da junção (x = 0) o raio interno ficava cerca de
3,7 mm menor que `Ri`, e a parede da base tinha cerca de 9,7 mm em vez de 6 mm. Calculando esse
cone deslocado analiticamente, o volume do nariz dá 0,212182 m³, o mesmo que o Onshape mediu.

**Correção.** O cone interno continua passando 1 cm da base, para a subtração não deixar faces
coincidentes, mas agora ao longo da própria geratriz, com raio
`RiExt = Ri + (Ri − rPonta·k)·1 cm / (Ln·k)`. Depois disso o nariz mede 0,1541779 m³, igual à
réplica.

**US$ 1 em PREMIUM T8.** Os 313 kg a mais aumentam a energia por viagem. Sem arredondar, a réplica
dá US$ 1795,385; somando 313 kg dá US$ 1795,632, que arredonda para 1796. É o mesmo efeito, não um
erro na fórmula de custo.

## Erros de compilação encontrados

1. **Chaves de enum no mapa `CUSTO_TUBO`.** Passaram a ser escritas entre parênteses,
   `(ProjetoTubo.T1) : 79.3`, como pede a documentação da linguagem (Values and types › Map).
   Escritas sem parênteses, viram uma chave de texto; essa forma não testei no Onshape.
2. **Acentos nos textos de interface.** Com acento em qualquer `"Name"` de parâmetro, em valor de
   enum usado como parâmetro ou no `"Feature Type Name"`, `getFeatureStudioSpecs` volta sem
   nenhuma feature. Escapes `í` também falham. Testei parâmetro por parâmetro: só os que
   tinham acento falhavam, e todos passaram depois de tirar os acentos. A API não devolve a
   mensagem do compilador, então não sei o texto exato do erro. Os comentários continuam com
   acento. A feature agora se chama **"Veiculo tubo a vacuo"**.

Mais nenhum erro: a regeneração terminou com status INFO (a mensagem do `reportFeatureInfo`) em
todos os casos. São 250 corpos sólidos no caso ECONOMICA.

## Limites desta verificação

- A conferência compara o Onshape com a réplica em JavaScript, que usa as mesmas fórmulas e
  hipóteses. Ela mostra que a geometria e as contas batem entre si, não que as hipóteses
  (marcadas [H] no `.fs`) estejam certas.
- Só variei o layout e o tubo; os demais parâmetros ficaram nos valores padrão.
