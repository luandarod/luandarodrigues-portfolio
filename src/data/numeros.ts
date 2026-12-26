// Números dos cards, lidos dos mesmos arquivos que alimentam os painéis.
//
// Os pipelines rodam uma vez por mês e commitam o resumo novo; o deploy sai
// daquele commit. Se estes números ficassem escritos à mão no card, eles
// divergiriam do painel a cada rodada, e quem clicasse veria duas versões do
// mesmo fato. Era o que já estava acontecendo: o card dizia 53% enquanto o
// painel calculava 52,5%.
import fila from '../../public/dashboards/fila-oncologica/data/resumo_fila.json';
import atlas from '../../public/dashboards/atlas-vacinacao-sarampo-brasil/data/resumo_nacional.json';

type Locale = 'en' | 'pt';

const LOCALIDADE: Record<Locale, string> = { en: 'en-US', pt: 'pt-BR' };

const inteiro = (n: number, l: Locale) => new Intl.NumberFormat(LOCALIDADE[l]).format(n);

const porcento = (n: number, l: Locale) =>
  new Intl.NumberFormat(LOCALIDADE[l], {
    minimumFractionDigits: 1,
    maximumFractionDigits: 1,
  }).format(n) + '%';

type Ano = { rotulo: string; pct_acima_60: number | null; tratados: number };

const serie = (fila.por_ano_tratamento as Ano[]).filter(
  (a) => a.pct_acima_60 !== null && /^\d{4}$/.test(a.rotulo),
);

// O ano corrente está sempre incompleto: o registro chega com meses de atraso,
// então citá-lo como se fosse fechado inventaria uma melhora.
const anoCorrente = String(new Date().getUTCFullYear());
const fechados = serie.filter((a) => a.rotulo !== anoCorrente);
const ultimo = fechados[fechados.length - 1];
const melhor = fechados.reduce((a, b) => (b.pct_acima_60! < a.pct_acima_60! ? b : a));

export const numeros = (l: Locale) => ({
  fila: {
    anoRecente: ultimo.rotulo,
    pctRecente: porcento(ultimo.pct_acima_60!, l),
    anoMelhor: melhor.rotulo,
    pctMelhor: porcento(melhor.pct_acima_60!, l),
    municipios: inteiro(fila.municipal_unidades, l),
    regioes: inteiro(fila.regiao_saude_unidades, l),
    semRegistro: inteiro(fila.cobertura.sem_registro, l),
    pctSemRegistro: porcento(fila.cobertura.pct_sem_registro, l),
    pctCauda120: porcento(fila.cauda.pct_dos_atrasados_acima_de_120, l),
    piso: porcento(fila.cobertura.piso_sobre_diagnosticados, l),
    teto: porcento(fila.cobertura.teto_sobre_diagnosticados, l),
  },
  atlas: {
    municipios: inteiro(atlas.municipios, l),
    regioes: inteiro(atlas.regioes_de_saude, l),
    anoRecente: String(atlas.ano_mais_recente),
  },
});
