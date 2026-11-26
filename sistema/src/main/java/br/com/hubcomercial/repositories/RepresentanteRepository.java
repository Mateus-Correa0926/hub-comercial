package br.com.hubcomercial.repositories;

import br.com.hubcomercial.entities.Representante;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface RepresentanteRepository extends JpaRepository<Representante, Integer> {
    List<Representante> findAllByOrderByNome();
    List<Representante> findByAtivoTrueOrderByNome();
}
