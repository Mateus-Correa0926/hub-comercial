package br.com.hubcomercial.config;

import br.com.hubcomercial.entities.Usuario;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.userdetails.UserDetails;
import java.util.Collection;
import java.util.List;

/** O usuário da sessão: guarda o perfil e, para o RCA, o representante ao qual ele está preso. */
public class UsuarioLogado implements UserDetails {

    private final Integer id;
    private final String login;
    private final String senhaHash;
    private final String perfil;
    private final Integer representanteId;
    private final String representanteNome;
    private final boolean ativo;
    private String nome;

    public UsuarioLogado(Usuario u) {
        this.id = u.getId();
        this.login = u.getLogin();
        this.senhaHash = u.getSenhaHash();
        this.perfil = u.getPerfil();
        this.nome = u.getNome();
        this.representanteId = u.getRepresentante() == null ? null : u.getRepresentante().getId();
        this.representanteNome = u.getRepresentante() == null ? null : u.getRepresentante().getNome();
        // RCA sem representante ligado ainda não foi liberado pelo gestor
        this.ativo = u.isAtivo() && (u.isGestor() || representanteId != null);
    }

    public Integer getId() { return id; }
    public String getNome() { return nome; }
    public void setNome(String nome) { this.nome = nome; }
    public String getPerfil() { return perfil; }
    public boolean isGestor() { return Usuario.GESTOR.equals(perfil); }
    public Integer getRepresentanteId() { return representanteId; }
    public String getRepresentanteNome() { return representanteNome; }

    /** Gestor escolhe o representante no filtro (ou nenhum = todos); o RCA fica preso no dele. */
    public Integer escopo(Integer filtro) {
        return isGestor() ? filtro : representanteId;
    }

    /** O usuário pode ver/alterar dados de um cliente dessa carteira? */
    public boolean podeVer(Integer representanteDoCliente) {
        return isGestor() || (representanteId != null && representanteId.equals(representanteDoCliente));
    }

    @Override public Collection<? extends GrantedAuthority> getAuthorities() {
        return List.of(new SimpleGrantedAuthority("ROLE_" + perfil));
    }
    @Override public String getPassword() { return senhaHash; }
    @Override public String getUsername() { return login; }
    @Override public boolean isAccountNonExpired() { return true; }
    @Override public boolean isAccountNonLocked() { return true; }
    @Override public boolean isCredentialsNonExpired() { return true; }
    @Override public boolean isEnabled() { return ativo; }
}
