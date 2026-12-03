"""Tests unitaires du repository branche."""

import pytest
from app.infrastructure.database.repositories import BrancheRepository
from app.infrastructure.database.session import get_test_session, reset_test_database
from app.domain.entities.branche import Branche
from app.domain.exceptions.branche import BrancheAlreadyExistsError, BrancheNotFoundError
from datetime import datetime


class TestBrancheRepository:
    """Tests du BrancheRepository."""

    def setup_method(self):
        """Réinitialise la base de test avant chaque test."""
        reset_test_database()

    def test_create_branche(self):
        """Création d'une branche."""
        with get_test_session() as session:
            repo = BrancheRepository(session)
            branche = Branche(
                id=None,
                nom="Production",
                created_at=datetime.now(),
            )
            created = repo.create(branche)

            assert created.id is not None
            assert created.nom == "Production"

    def test_create_duplicate_nom_raises(self):
        """Création avec nom existant lève une erreur."""
        with get_test_session() as session:
            repo = BrancheRepository(session)
            branche1 = Branche(
                id=None,
                nom="Production",
                created_at=datetime.now(),
            )
            repo.create(branche1)

            branche2 = Branche(
                id=None,
                nom="Production",
                created_at=datetime.now(),
            )
            with pytest.raises(BrancheAlreadyExistsError):
                repo.create(branche2)

    def test_get_by_id(self):
        """Récupération par ID."""
        with get_test_session() as session:
            repo = BrancheRepository(session)
            branche = Branche(
                id=None,
                nom="Maintenance",
                created_at=datetime.now(),
            )
            created = repo.create(branche)

            found = repo.get_by_id(created.id)
            assert found is not None
            assert found.id == created.id
            assert found.nom == "Maintenance"

    def test_get_by_id_not_found(self):
        """Récupération par ID inexistant retourne None."""
        with get_test_session() as session:
            repo = BrancheRepository(session)
            found = repo.get_by_id(999)
            assert found is None

    def test_get_by_nom(self):
        """Récupération par nom."""
        with get_test_session() as session:
            repo = BrancheRepository(session)
            branche = Branche(
                id=None,
                nom="Qualite",
                created_at=datetime.now(),
            )
            repo.create(branche)

            found = repo.get_by_nom("Qualite")
            assert found is not None
            assert found.nom == "Qualite"

    def test_get_by_nom_not_found(self):
        """Récupération par nom inexistant retourne None."""
        with get_test_session() as session:
            repo = BrancheRepository(session)
            found = repo.get_by_nom("Inexistant")
            assert found is None

    def test_exists_by_nom(self):
        """Vérification existence par nom."""
        with get_test_session() as session:
            repo = BrancheRepository(session)
            branche = Branche(
                id=None,
                nom="Existant",
                created_at=datetime.now(),
            )
            repo.create(branche)

            assert repo.exists_by_nom("Existant") is True
            assert repo.exists_by_nom("Inexistant") is False

    def test_get_all(self):
        """Récupération de toutes les branches."""
        with get_test_session() as session:
            repo = BrancheRepository(session)
            assert repo.get_all() == []

            for nom in ["Alpha", "Beta", "Gamma"]:
                branche = Branche(
                    id=None,
                    nom=nom,
                    created_at=datetime.now(),
                )
                repo.create(branche)

            all_branches = repo.get_all()
            assert len(all_branches) == 3
            # Vérifier l'ordre alphabétique
            assert [b.nom for b in all_branches] == ["Alpha", "Beta", "Gamma"]

    def test_update_branche(self):
        """Mise à jour d'une branche."""
        with get_test_session() as session:
            repo = BrancheRepository(session)
            branche = Branche(
                id=None,
                nom="Original",
                created_at=datetime.now(),
            )
            created = repo.create(branche)

            # Modifier
            updated_branche = Branche(
                id=created.id,
                nom="Modifiee",
                created_at=created.created_at,
            )
            updated = repo.update(updated_branche)

            assert updated.nom == "Modifiee"
            assert updated.id == created.id

    def test_update_nonexistent_raises(self):
        """Mise à jour de branche inexistante lève une erreur."""
        with get_test_session() as session:
            repo = BrancheRepository(session)
            branche = Branche(
                id=999,
                nom="Ghost",
                created_at=datetime.now(),
            )
            with pytest.raises(BrancheNotFoundError):
                repo.update(branche)

    def test_update_duplicate_nom_raises(self):
        """Mise à jour avec nom dupliqué lève une erreur."""
        with get_test_session() as session:
            repo = BrancheRepository(session)
            branche1 = Branche(id=None, nom="Branche1", created_at=datetime.now())
            branche2 = Branche(id=None, nom="Branche2", created_at=datetime.now())
            created1 = repo.create(branche1)
            created2 = repo.create(branche2)

            # Essayer de renommer branche2 en "Branche1"
            updated_branche = Branche(
                id=created2.id,
                nom="Branche1",
                created_at=created2.created_at,
            )
            with pytest.raises(BrancheAlreadyExistsError):
                repo.update(updated_branche)

    def test_delete_branche(self):
        """Suppression d'une branche."""
        with get_test_session() as session:
            repo = BrancheRepository(session)
            branche = Branche(
                id=None,
                nom="ASupprimer",
                created_at=datetime.now(),
            )
            created = repo.create(branche)

            result = repo.delete(created.id)
            assert result is True

            # Vérifier que supprimée
            assert repo.get_by_id(created.id) is None

    def test_delete_nonexistent_returns_false(self):
        """Suppression d'inexistant retourne False."""
        with get_test_session() as session:
            repo = BrancheRepository(session)
            result = repo.delete(999)
            assert result is False

    def test_count_branches(self):
        """Comptage des branches."""
        with get_test_session() as session:
            repo = BrancheRepository(session)
            assert repo.count() == 0

            for i in range(3):
                branche = Branche(
                    id=None,
                    nom=f"Branche{i}",
                    created_at=datetime.now(),
                )
                repo.create(branche)

            assert repo.count() == 3