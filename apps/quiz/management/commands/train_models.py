"""
Django management command to train all ML models.
Usage:
    python manage.py train_models
    python manage.py train_models --models quiz
    python manage.py train_models --models cnn
"""

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Train the Naive Bayes quiz model and (optionally) the CNN emotion model.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--models',
            choices=['all', 'quiz', 'cnn'],
            default='all',
            help='Which model(s) to train (default: all)',
        )

    def handle(self, *args, **options):
        target = options['models']

        if target in ('all', 'quiz'):
            self.stdout.write(self.style.MIGRATE_HEADING('\n── Training Naive Bayes Quiz Model ──'))
            from apps.quiz.ml_engine import generate_dataset, train_model
            self.stdout.write('Generating synthetic dataset…')
            df = generate_dataset()
            self.stdout.write(f'  Dataset: {df.shape[0]} rows')
            metrics = train_model(df)
            self.stdout.write(self.style.SUCCESS(
                f'  ✓ Quiz model trained — Accuracy: {metrics["accuracy"]:.2%}  '
                f'CV: {metrics["cv_mean"]:.2%} ± {metrics["cv_std"]:.2%}'
            ))

        if target in ('all', 'cnn'):
            self.stdout.write(self.style.MIGRATE_HEADING('\n── Training CNN Emotion Model ──'))
            from pathlib import Path
            from django.conf import settings
            dataset_path = Path(settings.BASE_DIR) / 'datasets' / 'face_dataset' / 'train'
            if not dataset_path.exists():
                self.stdout.write(self.style.WARNING(
                    '  ⚠ CNN dataset not found.\n'
                    '  Download FER-2013 from Kaggle and place in datasets/face_dataset/\n'
                    '  https://www.kaggle.com/datasets/msambare/fer2013\n'
                    '  Skipping CNN training.'
                ))
            else:
                from apps.video_analysis.cnn_engine import train_cnn
                self.stdout.write('  Starting CNN training (this may take a while)…')
                train_cnn()
                self.stdout.write(self.style.SUCCESS('  ✓ CNN model trained and saved.'))

        self.stdout.write(self.style.SUCCESS('\n✓ All requested models trained successfully.\n'))
