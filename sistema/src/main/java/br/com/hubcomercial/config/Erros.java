package br.com.hubcomercial.config;

/** Tira de uma exceção a mensagem que veio do banco (THROW das procedures e triggers). */
public final class Erros {

    private Erros() { }

    public static String mensagem(Throwable e) {
        Throwable raiz = e;
        while (raiz.getCause() != null && raiz.getCause() != raiz) raiz = raiz.getCause();
        String m = raiz.getMessage() == null ? e.toString() : raiz.getMessage();
        if (m.contains("REFERENCE constraint") || m.contains("FOREIGN KEY"))
            return "Não é possível excluir: existem registros ligados a este. Inative em vez de excluir.";
        if (m.contains("UNIQUE KEY") || m.contains("duplicate key"))
            return "Já existe um registro com esse valor (campo que não pode repetir).";
        return m;
    }
}
