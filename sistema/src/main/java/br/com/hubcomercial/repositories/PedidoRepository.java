package br.com.hubcomercial.repositories;

import br.com.hubcomercial.entities.Pedido;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import java.util.List;

public interface PedidoRepository extends JpaRepository<Pedido, Integer> {

    /** rep = 0 traz todos; status = "" traz todos. O recorte é pela carteira do cliente. */
    @Query("""
           select p from Pedido p join fetch p.cliente c join fetch c.representante r
            where (:rep = 0 or r.id = :rep)
              and (:status = '' or p.status = :status)
              and (:cliente = 0 or c.id = :cliente)
            order by p.dataOrcamento desc, p.id desc
           """)
    List<Pedido> buscar(@Param("rep") int rep, @Param("status") String status,
                        @Param("cliente") int cliente, Pageable limite);
}
