from django.core.management.base import BaseCommand
from django.db import transaction
from web_store_cards.models import TCG, Expansion, Carta, Raza, TipoCarta


class Command(BaseCommand):
    help = 'Limpia todos los datos de Mitos y Leyendas de la base de datos'

    def add_arguments(self, parser):
        parser.add_argument(
            '--confirmar',
            action='store_true',
            help='Confirma que deseas eliminar los datos',
        )
        parser.add_argument(
            '--todo',
            action='store_true',
            help='Elimina también el TCG (incluyendo razas y tipos)',
        )

    def handle(self, *args, **options):
        confirmar = options['confirmar']
        eliminar_todo = options['todo']
        
        self.stdout.write('\n' + '='*60)
        self.stdout.write(self.style.WARNING('⚠️  LIMPIEZA DE DATOS DE MITOS Y LEYENDAS'))
        self.stdout.write('='*60 + '\n')
        
        try:
            # Buscar TCG
            try:
                tcg = TCG.objects.get(nombre='Mitos y Leyendas')
            except TCG.DoesNotExist:
                self.stdout.write(self.style.WARNING('⚠️  No se encontró TCG "Mitos y Leyendas"'))
                return
            
            # Mostrar estadísticas actuales
            self.mostrar_estadisticas_actuales(tcg)
            
            if not confirmar:
                self.stdout.write('\n' + '='*60)
                self.stdout.write(self.style.WARNING('⚠️  MODO DE VISTA PREVIA'))
                self.stdout.write('='*60)
                self.stdout.write('\nPara ejecutar la limpieza, usa:')
                self.stdout.write(self.style.SUCCESS('  python manage.py limpiar_mitos --confirmar'))
                if eliminar_todo:
                    self.stdout.write(self.style.SUCCESS('  python manage.py limpiar_mitos --confirmar --todo'))
                self.stdout.write('')
                return
            
            # Confirmación final
            self.stdout.write('\n' + '='*60)
            self.stdout.write(self.style.ERROR('⚠️  ¡ADVERTENCIA!'))
            self.stdout.write('='*60)
            self.stdout.write('Esta acción eliminará TODOS los datos mostrados arriba.')
            respuesta = input('\n¿Estás seguro? Escribe "SI" para confirmar: ')
            
            if respuesta != 'SI':
                self.stdout.write(self.style.WARNING('\n❌ Operación cancelada\n'))
                return
            
            # Ejecutar limpieza
            self.limpiar_datos(tcg, eliminar_todo)
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'\n❌ Error: {e}'))
            import traceback
            self.stdout.write(traceback.format_exc())

    def mostrar_estadisticas_actuales(self, tcg):
        """Muestra qué se va a eliminar"""
        cartas = Carta.objects.filter(tcg=tcg).count()
        expansiones = Expansion.objects.filter(tcg=tcg).count()
        tipos = TipoCarta.objects.filter(tcg=tcg).count()
        razas = Raza.objects.filter(tcg=tcg).count()
        
        self.stdout.write('📊 Datos actuales en la base de datos:')
        self.stdout.write(f'  🎴 Cartas: {cartas}')
        self.stdout.write(f'  📦 Expansiones: {expansiones}')
        self.stdout.write(f'  🎭 Tipos de carta: {tipos}')
        self.stdout.write(f'  🐉 Razas: {razas}')

    @transaction.atomic
    def limpiar_datos(self, tcg, eliminar_todo):
        """Elimina los datos"""
        self.stdout.write('\n🗑️  Iniciando limpieza...\n')
        
        # 1. Eliminar cartas
        cartas_count = Carta.objects.filter(tcg=tcg).count()
        if cartas_count > 0:
            self.stdout.write(f'  🎴 Eliminando {cartas_count} cartas...')
            Carta.objects.filter(tcg=tcg).delete()
            self.stdout.write(self.style.SUCCESS('    ✅ Cartas eliminadas'))
        else:
            self.stdout.write('  ⚪ No hay cartas que eliminar')
        
        # 2. Eliminar expansiones
        expansiones_count = Expansion.objects.filter(tcg=tcg).count()
        if expansiones_count > 0:
            self.stdout.write(f'  📦 Eliminando {expansiones_count} expansiones...')
            Expansion.objects.filter(tcg=tcg).delete()
            self.stdout.write(self.style.SUCCESS('    ✅ Expansiones eliminadas'))
        else:
            self.stdout.write('  ⚪ No hay expansiones que eliminar')
        
        if eliminar_todo:
            # 3. Eliminar tipos de carta
            tipos_count = TipoCarta.objects.filter(tcg=tcg).count()
            if tipos_count > 0:
                self.stdout.write(f'  🎭 Eliminando {tipos_count} tipos de carta...')
                TipoCarta.objects.filter(tcg=tcg).delete()
                self.stdout.write(self.style.SUCCESS('    ✅ Tipos eliminados'))
            
            # 4. Eliminar razas
            razas_count = Raza.objects.filter(tcg=tcg).count()
            if razas_count > 0:
                self.stdout.write(f'  🐉 Eliminando {razas_count} razas...')
                Raza.objects.filter(tcg=tcg).delete()
                self.stdout.write(self.style.SUCCESS('    ✅ Razas eliminadas'))
            
            # 5. Eliminar TCG
            self.stdout.write(f'  🎮 Eliminando TCG "{tcg.nombre}"...')
            tcg.delete()
            self.stdout.write(self.style.SUCCESS('    ✅ TCG eliminado'))
        
        self.stdout.write('\n' + '='*60)
        self.stdout.write(self.style.SUCCESS('✅ LIMPIEZA COMPLETADA'))
        self.stdout.write('='*60 + '\n')