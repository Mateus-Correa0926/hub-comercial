package br.com.hubcomercial.repositories;

import br.com.hubcomercial.entities.Produto;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import java.util.List;

public interface ProdutoRepository extends JpaRepository<Produto, Integer> {

    @Query("""
           select p from Produto p join fetch p.categoria c
            where lower(p.descricao) like lower(concat('%', :busca, '%'))
               or lower(p.sku) like lower(concat('%', :busca, '%'))
               or lower(c.nome) like lower(concat('%', :busca, '%'))
            order by p.descricao
           """)
    List<Produto> buscar(@Param("busca") String busca);

    List<Produto> findByAtivoTrueOrderByDescricao();
}
