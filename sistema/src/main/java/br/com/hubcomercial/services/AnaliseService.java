package br.com.hubcomercial.services;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Tudo o que o sistema lê das VIEWS e FUNÇÕES do SQL Server.
 * As regras de negócio (ciclo, previsibilidade, lista de ação) estão no banco;
 * aqui só se filtra pelo representante e se entrega o resultado para as telas.
 * rep = null significa "todos os representantes" (só o gestor consegue isso).
 */
@Service
public class AnaliseService {

    private static final String MES_ATUAL = "ano = YEAR(GETDATE()) AND mes = MONTH(GETDATE())";

    private final JdbcTemplate jdbc;

    public AnaliseService(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    /** O id vai direto no SQL porque é um Integer vindo da sessão/filtro, nunca texto do usuário. */
    private static String arg(Integer rep) {
        return rep == null ? "NULL" : String.valueOf(rep.intValue());
    }

    private static String filtroRep(Integer rep, String coluna) {
        return rep == null ? "" : " AND " + coluna + " = " + rep.intValue();
    }

    // ------------------------------------------------------------------ visão geral

    public Map<String, Object> visaoGeral(Integer rep) {
        Map<String, Object> r = new LinkedHashMap<>();

        Map<String, Object> mes = jdbc.queryForMap(
                "SELECT ISNULL(SUM(meta),0) AS meta, ISNULL(SUM(realizado),0) AS realizado, "
                + "ISNULL(SUM(pedidos),0) AS pedidos FROM dbo.vw_meta_realizado WHERE " + MES_ATUAL
                + filtroRep(rep, "representante_id"));
        Map<String, Object> dias = diasUteisDoMes();
        BigDecimal meta = (BigDecimal) mes.get("meta");
        BigDecimal realizado = (BigDecimal) mes.get("realizado");
        int passados = ((Number) dias.get("passados")).intValue();
        int total = ((Number) dias.get("total")).intValue();
        BigDecimal projecao = passados == 0 ? BigDecimal.ZERO
                : realizado.multiply(BigDecimal.valueOf(total)).divide(BigDecimal.valueOf(passados), 2, RoundingMode.HALF_UP);

        r.put("meta", meta);
        r.put("realizado", realizado);
        r.put("pedidosMes", mes.get("pedidos"));
        r.put("percentual", percentual(realizado, meta));
        r.put("projecao", projecao);
        r.put("percentualProjecao", percentual(projecao, meta));
        r.put("diasPassados", passados);
        r.put("diasTotal", total);
        r.put("esperado", total == 0 ? BigDecimal.ZERO : BigDecimal.valueOf(100.0 * passados / total).setScale(1, RoundingMode.HALF_UP));

        r.putAll(jdbc.queryForMap(
                "SELECT COUNT(*) AS orcamentosAbertos, ISNULL(SUM(p.valor_total),0) AS valorAberto "
                + "FROM dbo.pedido p JOIN dbo.cliente c ON c.id = p.cliente_id WHERE p.status = 'ORCAMENTO'"
                + filtroRep(rep, "c.representante_id")));
        r.put("acoesPendentes", jdbc.queryForObject(
                "SELECT COUNT(*) FROM dbo.fn_lista_acao(" + arg(rep) + ", 6) WHERE contato_data IS NULL", Integer.class));
        r.put("estoqueBaixo", jdbc.queryForObject(
                "SELECT COUNT(*) FROM dbo.produto WHERE ativo = 1 AND estoque < estoque_minimo", Integer.class));
        return r;
    }

    public Map<String, Object> diasUteisDoMes() {
        return jdbc.queryForMap(
                "SELECT dbo.fn_dias_uteis(DATEFROMPARTS(YEAR(GETDATE()), MONTH(GETDATE()), 1), CAST(GETDATE() AS DATE)) AS passados, "
                + "dbo.fn_dias_uteis(DATEFROMPARTS(YEAR(GETDATE()), MONTH(GETDATE()), 1), EOMONTH(GETDATE())) AS total");
    }

    /** Meta x venda dos últimos 12 meses (gráfico da visão geral). */
    public List<Map<String, Object>> serieMensal(Integer rep) {
        return jdbc.queryForList(
                "SELECT CONCAT(RIGHT(CONCAT('0', mes), 2), '/', ano) AS rotulo, SUM(meta) AS meta, SUM(realizado) AS realizado "
                + "FROM dbo.vw_meta_realizado "
                + "WHERE DATEFROMPARTS(ano, mes, 1) > DATEADD(MONTH, -12, CAST(GETDATE() AS DATE)) "
                + "AND DATEFROMPARTS(ano, mes, 1) <= CAST(GETDATE() AS DATE)"
                + filtroRep(rep, "representante_id")
                + " GROUP BY ano, mes ORDER BY ano, mes");
    }

    // ------------------------------------------------------------------ metas

    /** Fechamento do mês por representante, com projeção e meta diária reajustada. */
    public List<Map<String, Object>> fechamentoDoMes(Integer rep) {
        Map<String, Object> dias = diasUteisDoMes();
        int passados = ((Number) dias.get("passados")).intValue();
        int total = ((Number) dias.get("total")).intValue();
        int restantes = Math.max(total - passados, 0);
        List<Map<String, Object>> linhas = jdbc.queryForList(
                "SELECT representante_id, representante, meta, realizado, percentual, falta, pedidos, clientes "
                + "FROM dbo.vw_meta_realizado WHERE " + MES_ATUAL + filtroRep(rep, "representante_id")
                + " ORDER BY percentual DESC");
        List<Map<String, Object>> saida = new ArrayList<>();
        for (Map<String, Object> l : linhas) {
            Map<String, Object> m = new LinkedHashMap<>(l);
            BigDecimal meta = (BigDecimal) l.get("meta");
            BigDecimal realizado = (BigDecimal) l.get("realizado");
            BigDecimal falta = (BigDecimal) l.get("falta");
            BigDecimal projecao = passados == 0 ? BigDecimal.ZERO
                    : realizado.multiply(BigDecimal.valueOf(total)).divide(BigDecimal.valueOf(passados), 2, RoundingMode.HALF_UP);
            m.put("projecao", projecao);
            m.put("percentualProjecao", percentual(projecao, meta));
            m.put("metaDiaria", total == 0 ? BigDecimal.ZERO : meta.divide(BigDecimal.valueOf(total), 2, RoundingMode.HALF_UP));
            m.put("metaDiariaReajustada", restantes == 0 ? falta : falta.divide(BigDecimal.valueOf(restantes), 2, RoundingMode.HALF_UP));
            m.put("barra", percentual(realizado, meta).min(BigDecimal.valueOf(100)));
            saida.add(m);
        }
        return saida;
    }

    // ------------------------------------------------------------------ ciclo do cliente

    public List<Map<String, Object>> cicloResumo(Integer rep) {
        return jdbc.queryForList(
                "SELECT situacao, COUNT(*) AS clientes, SUM(valor_total) AS valor FROM dbo.vw_ciclo_cliente WHERE 1 = 1"
                + filtroRep(rep, "representante_id") + " GROUP BY situacao ORDER BY COUNT(*) DESC");
    }

    public List<Map<String, Object>> ciclo(Integer rep, String situacao) {
        boolean filtra = situacao != null && !situacao.isBlank();
        String sql = "SELECT * FROM dbo.vw_ciclo_cliente WHERE 1 = 1" + filtroRep(rep, "representante_id")
                + (filtra ? " AND situacao = ?" : "") + " ORDER BY dias_sem_comprar DESC, razao_social";
        return filtra ? jdbc.queryForList(sql, situacao) : jdbc.queryForList(sql);
    }

    public Map<String, Object> cicloDoCliente(Integer clienteId) {
        List<Map<String, Object>> l = jdbc.queryForList("SELECT * FROM dbo.vw_ciclo_cliente WHERE cliente_id = ?", clienteId);
        return l.isEmpty() ? null : l.get(0);
    }

    // ------------------------------------------------------------------ previsibilidade

    public List<Map<String, Object>> previsibilidadeResumo(Integer rep) {
        return jdbc.queryForList(
                "SELECT evidencia, COUNT(*) AS pares, SUM(valor_lote) AS valor_lote, "
                + "SUM(CASE WHEN situacao IN ('ATRASADA','NA JANELA') THEN 1 ELSE 0 END) AS para_abordar "
                + "FROM dbo.fn_previsibilidade(" + arg(rep) + ") GROUP BY evidencia "
                + "ORDER BY CASE evidencia WHEN 'FORTE' THEN 1 WHEN 'MODERADA' THEN 2 ELSE 3 END");
    }

    public List<Map<String, Object>> previsibilidade(Integer rep, String evidencia, String situacao, Integer clienteId) {
        StringBuilder sql = new StringBuilder("SELECT * FROM dbo.fn_previsibilidade(" + arg(rep) + ") WHERE 1 = 1");
        List<Object> args = new ArrayList<>();
        if (evidencia != null && !evidencia.isBlank()) { sql.append(" AND evidencia = ?"); args.add(evidencia); }
        if (situacao != null && !situacao.isBlank()) { sql.append(" AND situacao = ?"); args.add(situacao); }
        if (clienteId != null) { sql.append(" AND cliente_id = ?"); args.add(clienteId); }
        sql.append(" ORDER BY CASE evidencia WHEN 'FORTE' THEN 1 WHEN 'MODERADA' THEN 2 ELSE 3 END, proxima_compra");
        return jdbc.queryForList(sql.toString(), args.toArray());
    }

    // ------------------------------------------------------------------ ação

    public List<Map<String, Object>> listaAcao(Integer rep, int meses, String lista) {
        return jdbc.queryForList(
                "SELECT * FROM dbo.fn_lista_acao(" + arg(rep) + ", " + meses + ") WHERE lista = ? "
                + "ORDER BY CASE WHEN contato_data IS NULL THEN 0 ELSE 1 END, prioridade, valor_referencia DESC", lista);
    }

    public List<Map<String, Object>> listaAcaoResumo(Integer rep, int meses) {
        return jdbc.queryForList(
                "SELECT lista, situacao, COUNT(*) AS clientes, "
                + "SUM(CASE WHEN contato_data IS NULL THEN 1 ELSE 0 END) AS pendentes, SUM(valor_referencia) AS valor "
                + "FROM dbo.fn_lista_acao(" + arg(rep) + ", " + meses + ") GROUP BY lista, situacao, prioridade "
                + "ORDER BY lista DESC, prioridade");
    }

    // ------------------------------------------------------------------ funil

    public List<Map<String, Object>> funilMensal(Integer rep) {
        return jdbc.queryForList(
                "SELECT CONCAT(RIGHT(CONCAT('0', mes), 2), '/', ano) AS rotulo, SUM(orcamentos) AS orcamentos, "
                + "SUM(faturados) AS faturados, SUM(cancelados) AS cancelados, SUM(em_aberto) AS em_aberto, "
                + "SUM(valor_orcado) AS valor_orcado, SUM(valor_faturado) AS valor_faturado, "
                + "CAST(100.0 * SUM(faturados) / NULLIF(SUM(orcamentos), 0) AS DECIMAL(5,1)) AS taxa_conversao, "
                + "CAST(1.0 * SUM(dias_para_fechar) / NULLIF(SUM(faturados), 0) AS DECIMAL(6,1)) AS dias_medios "
                + "FROM dbo.vw_funil_mensal "
                + "WHERE DATEFROMPARTS(ano, mes, 1) > DATEADD(MONTH, -12, CAST(GETDATE() AS DATE))"
                + filtroRep(rep, "representante_id") + " GROUP BY ano, mes ORDER BY ano, mes");
    }

    public List<Map<String, Object>> funilPorRepresentante(Integer rep) {
        return jdbc.queryForList(
                "SELECT representante, SUM(orcamentos) AS orcamentos, SUM(faturados) AS faturados, "
                + "SUM(cancelados) AS cancelados, SUM(em_aberto) AS em_aberto, SUM(valor_faturado) AS valor_faturado, "
                + "CAST(100.0 * SUM(faturados) / NULLIF(SUM(orcamentos), 0) AS DECIMAL(5,1)) AS taxa_conversao "
                + "FROM dbo.vw_funil_mensal "
                + "WHERE DATEFROMPARTS(ano, mes, 1) > DATEADD(MONTH, -12, CAST(GETDATE() AS DATE))"
                + filtroRep(rep, "representante_id") + " GROUP BY representante ORDER BY taxa_conversao DESC");
    }

    public List<Map<String, Object>> motivosCancelamento(Integer rep) {
        return jdbc.queryForList(
                "SELECT p.motivo_cancelamento AS motivo, COUNT(*) AS pedidos, SUM(p.valor_total) AS valor "
                + "FROM dbo.pedido p JOIN dbo.cliente c ON c.id = p.cliente_id "
                + "WHERE p.status = 'CANCELADO' AND p.data_orcamento > DATEADD(MONTH, -12, CAST(GETDATE() AS DATE))"
                + filtroRep(rep, "c.representante_id") + " GROUP BY p.motivo_cancelamento ORDER BY COUNT(*) DESC");
    }

    // ------------------------------------------------------------------ curva ABC e carteira

    public List<Map<String, Object>> curvaAbc() {
        return jdbc.queryForList("SELECT * FROM dbo.vw_curva_abc_produto ORDER BY valor DESC");
    }

    public List<Map<String, Object>> carteiras() {
        return jdbc.queryForList(
                "SELECT r.id, r.nome, r.ativo, COUNT(c.id) AS clientes, "
                + "ISNULL((SELECT SUM(p.valor_total) FROM dbo.pedido p JOIN dbo.cliente c2 ON c2.id = p.cliente_id "
                + "         WHERE c2.representante_id = r.id AND p.status = 'FATURADO' "
                + "           AND p.data_faturamento >= DATEADD(MONTH, -12, CAST(GETDATE() AS DATE))), 0) AS venda_12m "
                + "FROM dbo.representante r LEFT JOIN dbo.cliente c ON c.representante_id = r.id AND c.ativo = 1 "
                + "GROUP BY r.id, r.nome, r.ativo ORDER BY r.nome");
    }

    private static BigDecimal percentual(BigDecimal parte, BigDecimal todo) {
        if (todo == null || todo.signum() == 0) return BigDecimal.ZERO;
        return parte.multiply(BigDecimal.valueOf(100)).divide(todo, 1, RoundingMode.HALF_UP);
    }
}
