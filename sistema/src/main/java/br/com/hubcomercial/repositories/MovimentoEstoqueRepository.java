package br.com.hubcomercial.repositories;

import br.com.hubcomercial.entities.MovimentoEstoque;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface MovimentoEstoqueRepository extends JpaRepository<MovimentoEstoque, Integer> {
    @EntityGraph(attributePaths = "produto")
    List<MovimentoEstoque> findTop100ByTipoNotOrderByIdDesc(String tipo);
}
