#!/usr/bin/env python
"""
Script de génération de données de démonstration pour Inspection Manager.
Usage: python scripts/demo_data.py
"""

# ruff: noqa: T201, E402, RUF001
import os
import sys
from datetime import date, time, timedelta
from random import choice, randint

import django

# Configuration Django (doit être avant les imports des modèles)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.dev')
django.setup()

from django.contrib.auth import get_user_model

from apps.branches.models import Branch
from apps.inspections.models import Inspection
from apps.machines.models import Machine

User = get_user_model()

# Données de démonstration
BRANCHES = [
    ('Production', 'Unité de production principale - atelier usinage'),
    ('Maintenance', 'Service maintenance préventive et curative'),
    ('Qualité', 'Contrôle qualité et laboratoire'),
    ('Logistique', 'Entrepôt et gestion des flux'),
    ('Méthodes', 'Bureau des méthodes et industrialisation'),
]

MACHINES = [
    # Production
    ('Tour CNC 5 axes', 'MCH-PROD-001', 'Production', 'Mazak Integrex i-300'),
    ('Centre usinage vertical', 'MCH-PROD-002', 'Production', 'Haas VF-2SS'),
    ('Presse hydraulique 100T', 'MCH-PROD-003', 'Production', 'Schuler PH-100'),
    ('Robot soudage', 'MCH-PROD-004', 'Production', 'Fanuc ARC Mate 120iD'),
    ('Découpe laser', 'MCH-PROD-005', 'Production', 'Trumpf TruLaser 3030'),
    # Maintenance
    ('Compresseur air', 'MCH-MAINT-001', 'Maintenance', 'Atlas Copco GA 37'),
    ('Groupe électrogène', 'MCH-MAINT-002', 'Maintenance', 'Caterpillar C15'),
    ('Pont roulant 10T', 'MCH-MAINT-003', 'Maintenance', 'Konecranes CXT'),
    # Qualité
    ('Machine à mesurer 3D', 'MCH-QUAL-001', 'Qualité', 'Zeiss Contura G2'),
    ('Rugosimètre', 'MCH-QUAL-002', 'Qualité', 'Mitutoyo Surftest SJ-310'),
    # Logistique
    ('Chariot élévateur 3T', 'MCH-LOG-001', 'Logistique', 'Toyota Traigo 80'),
    ('Transpalette électrique', 'MCH-LOG-002', 'Logistique', 'Linde E15'),
    # Méthodes
    ('Imprimante 3D métal', 'MCH-METH-001', 'Méthodes', 'EOS M 290'),
]

ANOMALIES = [
    ('Usure anormale des outils', 'HIGH', 120),
    ('Fuite hydraulique', 'CRITICAL', 60),
    ('Vibration excessive', 'MEDIUM', 90),
    ('Surchauffe moteur', 'HIGH', 150),
    ('Bruits anormaux', 'LOW', 30),
    ('Défaut de précision', 'MEDIUM', 180),
    ('Câblage endommagé', 'HIGH', 90),
    ('Filtre encrassé', 'LOW', 15),
    ('Joint usé', 'MEDIUM', 45),
    ('Capteur défaillant', 'HIGH', 120),
    ('', '', 0),  # Pas d'anomalie
    ('', '', 0),
    ('', '', 0),
]

COMMENTS = [
    'Intervention planifiée semaine prochaine',
    'Surveillance renforcée',
    'Pièce de rechange commandée',
    'RAS',
    'À vérifier lors prochaine maintenance',
    'Rapport transmis au responsable',
    'Action corrective en cours',
    '',
]


def create_demo_data():
    print('=== Génération des données de démonstration ===\n')

    # 1. Créer l'utilisateur admin s'il n'existe pas
    admin_user, created = User.objects.get_or_create(
        username='admin',
        defaults={'email': 'admin@example.com', 'is_staff': True, 'is_superuser': True},
    )
    if created:
        admin_user.set_password('admin123')
        admin_user.save()
        print('✅ Utilisateur admin créé (mot de passe: admin123)')
    else:
        print('ℹ️ Utilisateur admin existe déjà')

    # 2. Créer les branches
    branch_objects = {}
    for name, desc in BRANCHES:
        branch, created = Branch.objects.get_or_create(name=name, defaults={'description': desc})
        branch_objects[name] = branch
        status = 'créée' if created else 'existe'
        print(f"✅ Branche '{name}' {status}")

    # 3. Créer les machines
    machine_objects = []
    for name, ref, branch_name, desc in MACHINES:
        branch = branch_objects[branch_name]
        machine, created = Machine.objects.get_or_create(
            reference=ref, defaults={'name': name, 'branch': branch, 'description': desc}
        )
        machine_objects.append(machine)
        status = 'créée' if created else 'existe'
        print(f"✅ Machine '{name}' ({ref}) - {branch_name} {status}")

    # 4. Créer les inspections
    print('\n📋 Création des inspections...')
    start_date = date.today() - timedelta(days=180)  # 6 mois d'historique
    inspections_created = 0

    for machine in machine_objects:
        # 5 à 15 inspections par machine
        num_inspections = randint(5, 15)
        for _ in range(num_inspections):
            inspection_date = start_date + timedelta(days=randint(0, 180))
            inspection_time = time(randint(6, 22), randint(0, 59))

            anomaly, criticality, est_time = choice(ANOMALIES)
            comment = choice(COMMENTS)

            Inspection.objects.get_or_create(
                machine=machine,
                inspection_date=inspection_date,
                inspection_time=inspection_time,
                anomaly=anomaly,
                criticality=criticality,
                estimated_intervention_minutes=est_time if est_time > 0 else None,
                comment=comment,
                created_by=admin_user,
            )
            inspections_created += 1

    print(f'\n✅ {inspections_created} inspections créées')

    # 5. Afficher un résumé
    print('\n=== Résumé ===')
    print(f'Branches: {Branch.objects.count()}')
    print(f'Machines: {Machine.objects.count()}')
    print(f'Inspections: {Inspection.objects.count()}')
    print(f'Utilisateurs: {User.objects.count()}')

    # Statistiques par criticité
    from django.db.models import Count

    crit_stats = (
        Inspection.objects.exclude(criticality='').values('criticality').annotate(c=Count('id'))
    )
    print('\nRépartition par criticité:')
    for s in crit_stats:
        label = dict(Inspection.Criticality.choices).get(s['criticality'], s['criticality'])
        print(f'  {label}: {s["c"]}')

    print('\n🎉 Données de démonstration générées avec succès !')
    print('\nConnexion: http://127.0.0.1:8000/')
    print('Identifiants: admin / admin123')


if __name__ == '__main__':
    create_demo_data()
