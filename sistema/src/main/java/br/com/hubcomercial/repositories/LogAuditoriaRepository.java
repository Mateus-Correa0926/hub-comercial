package br.com.hubcomercial.repositories;

import br.com.hubcomercial.entities.LogAuditoria;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface LogAuditoriaRepository extends JpaRepository<LogAuditoria, Integer> {
    List<LogAuditoria> findTop200ByOrderByIdDesc();
}
