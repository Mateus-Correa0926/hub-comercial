package br.com.hubcomercial.repositories;

import br.com.hubcomercial.entities.Meta;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import java.util.List;
import java.util.Optional;

public interface MetaRepository extends JpaRepository<Meta, Integer> {

    @Query("select m from Meta m join fetch m.representante r where m.ano = :ano order by m.mes desc, r.nome")
    List<Meta> doAno(@Param("ano") Integer ano);

    Optional<Meta> findByRepresentanteIdAndAnoAndMes(Integer representanteId, Integer ano, Integer mes);
}
