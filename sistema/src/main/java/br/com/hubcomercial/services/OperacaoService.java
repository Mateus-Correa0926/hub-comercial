package br.com.hubcomercial.services;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import java.time.LocalDate;

/**
 * Chamadas às STORED PROCEDURES do SQL Server. Cada procedure abre a própria
 * transação no banco; se ela der THROW, a exceção sobe até o controller, que
 * mostra a mensagem na tela.
 */
@Service
public class OperacaoService {

    private final JdbcTemplate jdbc;

    public OperacaoService(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    /** Orçamento vira venda. A trigger trg_pedido_estoque baixa o estoque. */
    public void faturarPedido(Integer pedidoId, LocalDate data) {
        jdbc.update("EXEC dbo.sp_faturar_pedido @pedido_id = ?, @data_faturamento = ?",
                pedidoId, data == null ? null : java.sql.Date.valueOf(data));
    }

    /** Cancela orçamento ou venda. Se era venda, a trigger devolve o estoque. */
    public void cancelarPedido(Integer pedidoId, String motivo) {
        jdbc.update("EXEC dbo.sp_cancelar_pedido @pedido_id = ?, @motivo = ?", pedidoId, motivo);
    }

    /** Registra o contato da tela Ação; o motivo é preenchido pela procedure. */
    public void registrarContato(Integer clienteId, Integer usuarioId, String lista, String resultado, String observacao) {
        jdbc.update("EXEC dbo.sp_registrar_contato @cliente_id = ?, @usuario_id = ?, @lista = ?, @resultado = ?, @observacao = ?",
                clienteId, usuarioId, lista, resultado, observacao);
    }

    /** Distribui a carteira de um representante. Devolve quantos clientes mudaram de dono. */
    public int distribuirCarteira(Integer origemId, Integer destinoId, boolean inativarOrigem) {
        Integer movidos = jdbc.queryForObject(
                "EXEC dbo.sp_distribuir_carteira @origem_id = ?, @destino_id = ?, @inativar_origem = ?",
                Integer.class, origemId, destinoId, inativarOrigem);
        return movidos == null ? 0 : movidos;
    }
}
