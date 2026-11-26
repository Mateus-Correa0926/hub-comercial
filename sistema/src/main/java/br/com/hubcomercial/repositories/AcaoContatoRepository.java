package br.com.hubcomercial.repositories;

import br.com.hubcomercial.entities.AcaoContato;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import java.util.List;

public interface AcaoContatoRepository extends JpaRepository<AcaoContato, Integer> {

    @Query("select a from AcaoContato a join fetch a.usuario where a.cliente.id = :cliente order by a.dataContato desc, a.id desc")
    List<AcaoContato> doCliente(@Param("cliente") Integer cliente);
}
