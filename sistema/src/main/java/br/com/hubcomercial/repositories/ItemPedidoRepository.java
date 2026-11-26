package br.com.hubcomercial.repositories;

import br.com.hubcomercial.entities.ItemPedido;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import java.util.List;
import java.util.Optional;

public interface ItemPedidoRepository extends JpaRepository<ItemPedido, Integer> {

    @Query("select i from ItemPedido i join fetch i.produto where i.pedido.id = :pedido order by i.id")
    List<ItemPedido> doPedido(@Param("pedido") Integer pedido);

    Optional<ItemPedido> findByPedidoIdAndProdutoId(Integer pedidoId, Integer produtoId);
}
