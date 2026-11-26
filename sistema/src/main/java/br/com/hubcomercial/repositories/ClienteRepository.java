package br.com.hubcomercial.repositories;

import br.com.hubcomercial.entities.Cliente;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import java.util.List;
import java.util.Optional;

public interface ClienteRepository extends JpaRepository<Cliente, Integer> {

    /** rep = 0 traz todos os representantes; busca = "" traz todos os nomes. */
    @Query("""
           select c from Cliente c join fetch c.representante r
            where (:rep = 0 or r.id = :rep)
              and (lower(c.razaoSocial) like lower(concat('%', :busca, '%'))
                or lower(c.fantasia) like lower(concat('%', :busca, '%'))
                or c.cnpj like concat('%', :busca, '%')
                or lower(c.cidade) like lower(concat('%', :busca, '%')))
            order by c.razaoSocial
           """)
    List<Cliente> buscar(@Param("rep") int rep, @Param("busca") String busca);

    Optional<Cliente> findByCnpj(String cnpj);
}
