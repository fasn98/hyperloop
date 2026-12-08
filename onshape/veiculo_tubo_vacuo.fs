// ============================================================================
// Veículo para tubo a vácuo — modelo paramétrico de massa e custo por passageiro
// Projeto FutureVerse / trem por gravidade, 07/12/2026
//
// COMO USAR: no Onshape, crie uma Feature Studio. MANTENHA as duas primeiras
// linhas que o Onshape gera ("FeatureScript ...;" e "import(path : ...)") e
// cole TUDO o que está abaixo desta caixa de comentário logo depois delas.
// Depois, num Part Studio, use a feature "Veiculo tubo a vacuo".
//
// O que a feature faz:
//  - desenha o casco (cilindro + 2 narizes cônicos ocos), as cavernas (anéis),
//    o piso e as poltronas;
//  - mede o volume real dessas peças com evVolume e multiplica pela densidade;
//  - soma as massas que não são geometria (maglev, sistemas, acabamento);
//  - calcula peso vazio, peso cheio, número de lugares e o custo médio por
//    passageiro para o projeto de tubo escolhido (os 8 melhores do otimizador);
//  - mostra tudo no painel da feature e cria variáveis (#massaVazia_kg etc.).
// Valores padrão marcados [H] são hipóteses do estudo, a confirmar.
// ============================================================================

export enum LayoutCabine
{
    annotation { "Name" : "Economica (5 lado a lado, 81 cm)" }
    ECONOMICA,
    annotation { "Name" : "Mista (6 fileiras executivas + economica)" }
    MISTA,
    annotation { "Name" : "Premium (3 lado a lado, 150 cm)" }
    PREMIUM
}

export enum MaterialCasco
{
    annotation { "Name" : "Aluminio (2.700 kg/m3)" }
    ALUMINIO,
    annotation { "Name" : "Fibra de carbono (1.600 kg/m3)" }
    CARBONO
}

export enum ProjetoTubo
{
    annotation { "Name" : "1: aco, 40 m, aneis 2 m, fibra a cada 150 m (US$ 79,3 mi/km)" }
    T1,
    annotation { "Name" : "2: aco, 50 m, aneis 2 m, fibra 150 m (US$ 80,8 mi/km)" }
    T2,
    annotation { "Name" : "3: aco, 60 m, aneis 2 m, fibra 150 m (US$ 82,1 mi/km)" }
    T3,
    annotation { "Name" : "4: aco, 40 m, aneis 3 m, fibra 150 m (US$ 83,1 mi/km)" }
    T4,
    annotation { "Name" : "5: aco, 70 m, aneis 2 m, fibra 150 m (US$ 83,3 mi/km)" }
    T5,
    annotation { "Name" : "6: aco, 40 m, aneis 1 m, fibra 100 m (US$ 83,5 mi/km)" }
    T6,
    annotation { "Name" : "7: aco, 40 m, aneis 5 m, fibra 200 m (US$ 84,1 mi/km)" }
    T7,
    annotation { "Name" : "8: aco, 80 m, aneis 2 m, fibra 150 m (US$ 84,4 mi/km)" }
    T8
}

const CUSTO_TUBO = {
        (ProjetoTubo.T1) : 79.3, (ProjetoTubo.T2) : 80.8, (ProjetoTubo.T3) : 82.1, (ProjetoTubo.T4) : 83.1,
        (ProjetoTubo.T5) : 83.3, (ProjetoTubo.T6) : 83.5, (ProjetoTubo.T7) : 84.1, (ProjetoTubo.T8) : 84.4
    };

annotation { "Feature Type Name" : "Veiculo tubo a vacuo" }
export const veiculoTuboVacuo = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Projeto do tubo (otimizador)" }
        definition.tubo is ProjetoTubo;

        annotation { "Name" : "Layout da cabine" }
        definition.layout is LayoutCabine;

        annotation { "Name" : "Material do casco" }
        definition.material is MaterialCasco;

        annotation { "Name" : "Diametro externo do veiculo" }
        isLength(definition.diam, { (meter) : [1.5, 3.5, 4.8] } as LengthBoundSpec);

        annotation { "Name" : "Comprimento da parte cilindrica" }
        isLength(definition.compCil, { (meter) : [5, 36, 200] } as LengthBoundSpec);

        annotation { "Name" : "Comprimento de cada nariz" }
        isLength(definition.compNariz, { (meter) : [0.5, 4, 20] } as LengthBoundSpec);

        annotation { "Name" : "Espessura do casco" }
        isLength(definition.espCasco, { (millimeter) : [1, 6, 50] } as LengthBoundSpec);

        annotation { "Name" : "Espacamento das cavernas (aneis)" }
        isLength(definition.espCaverna, { (meter) : [0.2, 0.6, 3] } as LengthBoundSpec);

        annotation { "Name" : "Zona de servico (eclusas, copa, banheiros)" }
        isLength(definition.servico, { (meter) : [0, 6, 50] } as LengthBoundSpec);

        annotation { "Name" : "Maglev + motor linear, kg por m [H]" }
        isReal(definition.maglevKgM, { (unitless) : [0, 350, 3000] } as RealBoundSpec);

        annotation { "Name" : "Sistemas: ar, energia, controle, portas, kg [H]" }
        isReal(definition.sistemasKg, { (unitless) : [0, 6800, 50000] } as RealBoundSpec);

        annotation { "Name" : "Tripulacao e equipe de entretenimento" }
        isInteger(definition.tripulacao, { (unitless) : [0, 6, 100] } as IntegerBoundSpec);

        annotation { "Name" : "Carga no porao, kg" }
        isReal(definition.cargaKg, { (unitless) : [0, 2000, 50000] } as RealBoundSpec);

        annotation { "Name" : "Ocupacao media (0 a 1)" }
        isReal(definition.ocupacao, { (unitless) : [0.05, 0.8, 1] } as RealBoundSpec);

        annotation { "Name" : "Partidas por hora por sentido" }
        isReal(definition.partidas, { (unitless) : [1, 30, 120] } as RealBoundSpec);

        annotation { "Name" : "Desenhar poltronas", "Default" : true }
        definition.desenharPoltronas is boolean;
    }
    {
        // ---------------- constantes do estudo ----------------
        const rho = definition.material == MaterialCasco.ALUMINIO ? 2700 : 1600; // kg/m³
        const rhoPiso = 400;          // painel sanduíche, densidade equivalente [H]
        const espPiso = 0.025;        // m [H]
        const alturaCaverna = 0.08;   // m, profundidade radial do anel [H]
        const larguraCaverna = 0.004; // m, alma equivalente [H]
        const acabamentoKgM2 = 12;    // kg/m² de cabine [H]
        const passageiroKg = 80;
        const bagagemKg = 20;
        const tripKg = 90;

        const R = definition.diam / 2;
        const t = definition.espCasco;
        const Ri = R - t;
        const Lc = definition.compCil;
        const Ln = definition.compNariz;
        const rPonta = 0.15 * R;
        const k = Ri / R;

        // ---------------- casco cilíndrico (eixo X) ----------------
        fCylinder(context, id + "cilExt", { "bottomCenter" : vector(0, 0, 0) * meter, "topCenter" : vector(Lc, 0 * meter, 0 * meter), "radius" : R });
        fCylinder(context, id + "cilInt", { "bottomCenter" : vector(-0.01, 0, 0) * meter, "topCenter" : vector(Lc + 0.01 * meter, 0 * meter, 0 * meter), "radius" : Ri });
        opBoolean(context, id + "cascoCil", { "tools" : qCreatedBy(id + "cilInt", EntityType.BODY), "targets" : qCreatedBy(id + "cilExt", EntityType.BODY), "operationType" : BooleanOperationType.SUBTRACTION });

        // ---------------- narizes cônicos ocos ----------------
        // O cone interno passa 1 cm da base (para a subtração não deixar face coincidente),
        // mas ao longo da própria geratriz: em x = 0 o raio continua Ri e a parede fica com
        // a espessura nominal. (Antes o cone era só deslocado 1 cm e a parede da base ficava
        // com ~9,7 mm, somando ~313 kg ao casco; ver onshape/RESULTADOS.md.)
        const ext = 0.01 * meter;
        const RiExt = Ri + (Ri - rPonta * k) * ext / (Ln * k);
        fCone(context, id + "nzTrasExt", { "bottomCenter" : vector(0 * meter, 0 * meter, 0 * meter), "topCenter" : vector(-Ln, 0 * meter, 0 * meter), "bottomRadius" : R, "topRadius" : rPonta });
        fCone(context, id + "nzTrasInt", { "bottomCenter" : vector(ext, 0 * meter, 0 * meter), "topCenter" : vector(-Ln * k, 0 * meter, 0 * meter), "bottomRadius" : RiExt, "topRadius" : rPonta * k });
        opBoolean(context, id + "nzTras", { "tools" : qCreatedBy(id + "nzTrasInt", EntityType.BODY), "targets" : qCreatedBy(id + "nzTrasExt", EntityType.BODY), "operationType" : BooleanOperationType.SUBTRACTION });
        fCone(context, id + "nzFrenExt", { "bottomCenter" : vector(Lc, 0 * meter, 0 * meter), "topCenter" : vector(Lc + Ln, 0 * meter, 0 * meter), "bottomRadius" : R, "topRadius" : rPonta });
        fCone(context, id + "nzFrenInt", { "bottomCenter" : vector(Lc - ext, 0 * meter, 0 * meter), "topCenter" : vector(Lc + Ln * k, 0 * meter, 0 * meter), "bottomRadius" : RiExt, "topRadius" : rPonta * k });
        opBoolean(context, id + "nzFren", { "tools" : qCreatedBy(id + "nzFrenInt", EntityType.BODY), "targets" : qCreatedBy(id + "nzFrenExt", EntityType.BODY), "operationType" : BooleanOperationType.SUBTRACTION });

        // ---------------- cavernas (anéis internos) ----------------
        const nCav = floor(Lc / definition.espCaverna) + 1;
        for (var i = 0; i < nCav; i += 1)
        {
            const x = min(i * definition.espCaverna, Lc - larguraCaverna * meter);
            fCylinder(context, id + ("cavE" ~ i), { "bottomCenter" : vector(x, 0 * meter, 0 * meter), "topCenter" : vector(x + larguraCaverna * meter, 0 * meter, 0 * meter), "radius" : Ri });
            fCylinder(context, id + ("cavI" ~ i), { "bottomCenter" : vector(x - 0.001 * meter, 0 * meter, 0 * meter), "topCenter" : vector(x + (larguraCaverna + 0.001) * meter, 0 * meter, 0 * meter), "radius" : Ri - alturaCaverna * meter });
            opBoolean(context, id + ("cav" ~ i), { "tools" : qCreatedBy(id + ("cavI" ~ i), EntityType.BODY), "targets" : qCreatedBy(id + ("cavE" ~ i), EntityType.BODY), "operationType" : BooleanOperationType.SUBTRACTION });
        }

        // ---------------- piso ----------------
        const yPiso = -0.3 * Ri;
        const largPiso = 2 * sqrt(Ri * Ri - yPiso * yPiso);
        fCuboid(context, id + "piso", { "corner1" : vector(0 * meter, -largPiso / 2, yPiso - espPiso * meter), "corner2" : vector(Lc, largPiso / 2, yPiso) });

        // ---------------- poltronas (layout) ----------------
        var lado = 5; var passo = 0.81; var kgPolt = 10;
        var filasFrente = 0; var ladoF = 0; var passoF = 0; var kgPoltF = 0;
        if (definition.layout == LayoutCabine.MISTA)
        {
            filasFrente = 6; ladoF = 4; passoF = 1.0; kgPoltF = 22;
        }
        else if (definition.layout == LayoutCabine.PREMIUM)
        {
            lado = 3; passo = 1.5; kgPolt = 30;
        }
        const cabine = (Lc - definition.servico) / meter;
        filasFrente = min(filasFrente, floor(cabine / max(passoF, 0.01)));
        const filas = floor((cabine - filasFrente * passoF) / passo);
        const lugares = filasFrente * ladoF + filas * lado;
        const massaPoltronas = filasFrente * ladoF * kgPoltF + filas * lado * kgPolt;

        if (definition.desenharPoltronas)
        {
            var x0 = definition.servico / 2;
            var n = 0;
            for (var f = 0; f < filasFrente + filas; f += 1)
            {
                const naFrente = f < filasFrente;
                const nl = naFrente ? ladoF : lado;
                const p = (naFrente ? passoF : passo) * meter;
                const larg = (largPiso - 0.6 * meter) / nl; // 0,6 m de corredor
                for (var j = 0; j < nl; j += 1)
                {
                    const y0 = -largPiso / 2 + j * larg + (j >= nl / 2 ? 0.6 * meter : 0 * meter);
                    fCuboid(context, id + ("polt" ~ n), { "corner1" : vector(x0 + 0.1 * meter, y0 + 0.03 * meter, yPiso), "corner2" : vector(x0 + p * 0.7, y0 + larg - 0.03 * meter, yPiso + 1.1 * meter) });
                    n += 1;
                }
                x0 = x0 + p;
            }
        }

        // ---------------- massas medidas na geometria ----------------
        const qCasco = qUnion([qCreatedBy(id + "cilExt", EntityType.BODY), qCreatedBy(id + "nzTrasExt", EntityType.BODY), qCreatedBy(id + "nzFrenExt", EntityType.BODY)]);
        var qCav = [];
        for (var i = 0; i < nCav; i += 1)
            qCav = append(qCav, qCreatedBy(id + ("cavE" ~ i), EntityType.BODY));
        const volCasco = evVolume(context, { "entities" : qCasco }) / (meter ^ 3);
        const volCav = evVolume(context, { "entities" : qUnion(qCav) }) / (meter ^ 3);
        const volPiso = evVolume(context, { "entities" : qCreatedBy(id + "piso", EntityType.BODY) }) / (meter ^ 3);

        const mCasco = (volCasco + volCav) * rho;
        const mPiso = volPiso * rhoPiso;
        const mAcab = acabamentoKgM2 * (largPiso / meter) * (Lc / meter);
        const mMaglev = definition.maglevKgM * (Lc / meter);
        const vazio = mCasco + mPiso + massaPoltronas + mAcab + mMaglev + definition.sistemasKg;
        const cheio = vazio + lugares * (passageiroKg + bagagemKg) + definition.tripulacao * tripKg + definition.cargaKg;

        // ---------------- custo médio por passageiro (linha NY–Londres) ----------------
        // Mesmas premissas do simulador: 5.570 km (300 km em terra a US$ 240 mi/km),
        // 2 estações de US$ 5 bi, US$ 50 mi por veículo [H], 20 h/dia, juros 5%,
        // vida 50 anos, manutenção 1,5% ao ano, 0,2 g, energia a US$ 80/MWh.
        const L = 5570.0; const terra = 300.0;
        const a = 0.2 * 9.81;
        const tViagem = 2 * sqrt(L * 1000 / a); // s
        const vPico = sqrt(a * L * 1000);
        const mMedia = vazio + definition.ocupacao * (cheio - vazio);
        const energiaJ = 0.5 * mMedia * vPico * vPico * (1 / 0.9 - 0.8) + 100000 * tViagem;
        const intervalo = 60 / definition.partidas;
        const frota = ceil(2 * (tViagem / 60 + 30) / intervalo * 1.15);
        const viagensAno = definition.partidas * 20 * 365 * 2;
        const passageirosAno = viagensAno * lugares * definition.ocupacao;
        const r = 0.05; const nAnos = 50;
        const frc = r * (1 + r) ^ nAnos / ((1 + r) ^ nAnos - 1);
        const capex = (L - terra) * CUSTO_TUBO[definition.tubo] * 1e6 + terra * 240e6 + 2 * 5e9 + frota * 50e6;
        const anual = capex * (frc + 0.015) + viagensAno * energiaJ / 3.6e9 * 80;
        const custoPax = anual / passageirosAno;

        // ---------------- saída ----------------
        setVariable(context, "massaVazia_kg", round(vazio));
        setVariable(context, "massaCheia_kg", round(cheio));
        setVariable(context, "lugares", lugares);
        setVariable(context, "custoPorPassageiro_USD", round(custoPax));
        reportFeatureInfo(context, id,
            "Lugares: " ~ lugares ~
            " | Vazio: " ~ round(vazio) ~ " kg | Cheio: " ~ round(cheio) ~ " kg" ~
            " | Casco+cavernas: " ~ round(mCasco) ~ " kg | Maglev: " ~ round(mMaglev) ~ " kg" ~
            " | Passageiros/ano: " ~ round(passageirosAno / 1e5) / 10 ~ " mi" ~
            " | Custo médio por passageiro: US$ " ~ round(custoPax) ~
            " | Viagem: " ~ round(tViagem / 60) ~ " min, frota " ~ frota);
        println("Veículo tubo a vácuo -> vazio " ~ round(vazio) ~ " kg, cheio " ~ round(cheio) ~ " kg, " ~ lugares ~ " lugares, US$ " ~ round(custoPax) ~ " por passageiro");
    });
