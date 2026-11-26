package br.com.hubcomercial.config;

import org.springframework.stereotype.Component;
import java.math.BigDecimal;
import java.text.DecimalFormat;
import java.text.DecimalFormatSymbols;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.Locale;

/** Formatação brasileira para as telas: use ${@fmt.moeda(valor)}, ${@fmt.data(d)} etc. */
@Component("fmt")
public class Formato {

    private static final DecimalFormatSymbols BR = new DecimalFormatSymbols(new Locale("pt", "BR"));
    private static final DateTimeFormatter DATA = DateTimeFormatter.ofPattern("dd/MM/yyyy");
    private static final DateTimeFormatter DATA_HORA = DateTimeFormatter.ofPattern("dd/MM/yyyy HH:mm");

    public String moeda(Object v) {
        return v == null ? "-" : "R$ " + new DecimalFormat("#,##0.00", BR).format(new BigDecimal(v.toString()));
    }

    public String num(Object v) {
        return v == null ? "-" : new DecimalFormat("#,##0", BR).format(new BigDecimal(v.toString()));
    }

    public String dec(Object v) {
        return v == null ? "-" : new DecimalFormat("#,##0.00", BR).format(new BigDecimal(v.toString()));
    }

    public String pct(Object v) {
        return v == null ? "-" : new DecimalFormat("#,##0.0", BR).format(new BigDecimal(v.toString())) + "%";
    }

    public String data(Object v) {
        if (v == null) return "-";
        if (v instanceof LocalDate d) return d.format(DATA);
        if (v instanceof LocalDateTime d) return d.format(DATA_HORA);
        if (v instanceof java.sql.Date d) return d.toLocalDate().format(DATA);
        if (v instanceof java.sql.Timestamp t) return t.toLocalDateTime().format(DATA_HORA);
        return v.toString();
    }

    public String cnpj(String c) {
        if (c == null || c.length() != 14) return c;
        return c.substring(0, 2) + "." + c.substring(2, 5) + "." + c.substring(5, 8) + "/"
                + c.substring(8, 12) + "-" + c.substring(12);
    }

    /** Nome amigável dos resultados de contato. */
    public String resultado(Object r) {
        if (r == null) return "-";
        return switch (r.toString()) {
            case "COMPROU" -> "Comprou";
            case "VAI_COMPRAR" -> "Vai comprar";
            case "SEM_INTERESSE" -> "Sem interesse";
            case "SEM_RESPOSTA" -> "Sem resposta";
            default -> r.toString();
        };
    }

    /** Classe CSS da etiqueta de cada situação. */
    public String cor(Object situacao) {
        if (situacao == null) return "cinza";
        String s = situacao.toString().toUpperCase();
        if (s.contains("CHURN") || s.contains("PARADA") || s.contains("CANCELADO") || s.equals("FRIO")
                || s.equals("FRACA") || s.equals("C")) return "vermelho";
        if (s.contains("ATRASAD") || s.equals("MORNO") || s.contains("OBSERVA") || s.equals("MODERADA")
                || s.equals("ORCAMENTO") || s.equals("B")) return "amarelo";
        if (s.contains("JANELA") || s.equals("QUENTE")) return "azul";
        if (s.contains("NO PRAZO") || s.equals("FATURADO") || s.equals("FORTE") || s.equals("A")) return "verde";
        return "cinza";
    }
}
