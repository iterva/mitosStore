import json
from datetime import datetime
from django.core.management.base import BaseCommand
from django.db import transaction
from web_store_cards.models import TCG, Expansion, Carta, Raza, TipoCarta


class Command(BaseCommand):
    help = 'Importa cartas de Mitos y Leyendas desde JSON'

    def add_arguments(self, parser):
        parser.add_argument(
            '--archivo',
            type=str,
            default='cartas_mitos.json',
            help='Archivo JSON a importar',
        )
        parser.add_argument(
            '--limite',
            type=int,
            help='Límite de cartas a importar (para pruebas)',
        )

    def handle(self, *args, **options):
        archivo = options['archivo']
        limite = options.get('limite')
        
        self.stdout.write(self.style.SUCCESS('\n🚀 Importando Mitos y Leyendas...\n'))
        
        try:
            # Leer JSON
            with open(archivo, 'r', encoding='utf-8') as f:
                datos = json.load(f)
            
            # Obtener o crear TCG
            tcg, created = TCG.objects.get_or_create(
                nombre='Mitos y Leyendas',
                defaults={
                    'descripcion': 'Juego de cartas coleccionables latinoamericano',
                    'sitio_web': 'https://www.myl.cl',
                    'activo': True
                }
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(f'✅ TCG creado: {tcg.nombre}'))
            else:
                self.stdout.write(self.style.WARNING(f'⚠️  TCG existente: {tcg.nombre}'))
            
            # Importar ediciones
            if 'editions' in datos:
                self.stdout.write(f'\n📦 Procesando {len(datos["editions"])} ediciones...')
                self.importar_ediciones(tcg, datos['editions'])
            
            # Importar cartas
            if 'cards' in datos:
                total_cartas = len(datos['cards'])
                if limite:
                    self.stdout.write(f'\n🎴 Procesando {limite} de {total_cartas} cartas...')
                else:
                    self.stdout.write(f'\n🎴 Procesando {total_cartas} cartas...')
                self.importar_cartas(tcg, datos['cards'], limite)
            
            self.mostrar_estadisticas(tcg)
            
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f'\n❌ Archivo no encontrado: {archivo}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'\n❌ Error: {e}'))
            import traceback
            self.stdout.write(traceback.format_exc())

    def parsear_fecha(self, fecha_str):
        """Convierte fecha ISO a formato YYYY-MM-DD"""
        if not fecha_str:
            return None
        try:
            # Parsear fecha ISO 8601 y convertir a YYYY-MM-DD
            dt = datetime.fromisoformat(fecha_str.replace('Z', '+00:00'))
            return dt.date()  # Retorna solo la fecha sin hora
        except:
            return None

    @transaction.atomic
    def importar_ediciones(self, tcg, ediciones_data):
        """Importa ediciones/expansiones"""
        contador = 0
        errores = 0
        
        for edicion_data in ediciones_data:
            try:
                # Parsear fecha de lanzamiento
                fecha_release = self.parsear_fecha(edicion_data.get('release'))
                
                expansion, created = Expansion.objects.update_or_create(
                    id_externo=str(edicion_data.get('id')),
                    tcg=tcg,
                    defaults={
                        'slug': edicion_data.get('slug', ''),
                        'nombre': edicion_data.get('title', 'Sin título'),
                        'orden': edicion_data.get('order', 0),
                        'fecha_lanzamiento': fecha_release,
                        'logo': edicion_data.get('logo'),
                        'total_cartas': edicion_data.get('totalCards', 0),
                    }
                )
                
                contador += 1
                action = '✅' if created else '🔄'
                fecha_str = fecha_release.strftime('%Y-%m-%d') if fecha_release else 'Sin fecha'
                self.stdout.write(f'  {action} {expansion.nombre} - {fecha_str} ({expansion.total_cartas} cartas)')
                
            except Exception as e:
                errores += 1
                self.stdout.write(self.style.ERROR(f'  ❌ Error en {edicion_data.get("title")}: {str(e)}'))
        
        self.stdout.write(self.style.SUCCESS(f'\n✅ {contador} ediciones procesadas'))
        if errores > 0:
            self.stdout.write(self.style.WARNING(f'⚠️  {errores} errores en ediciones'))

    @transaction.atomic
    def importar_cartas(self, tcg, cartas_data, limite=None):
        """Importa cartas"""
        TIPO_MAP = {
            '1': 'Aliado', '2': 'Talismán', '3': 'Arma',
            '4': 'Tótem', '5': 'Artefacto',
        }
        
        RAREZA_MAP = {
            '0': 'Común', '1': 'Infrecuente', '2': 'Rara',
            '3': 'Ultra Rara', '4': 'Secreta', '5': 'Mítica',
            '6': 'Especial', '7': 'Promocional', '9': 'Única',
        }
        
        RAZA_MAP = {
            '0': 'Sin Raza', '1': 'Caballero', '2': 'Bestia',
            '3': 'Clérigo', '4': 'Guerrero', '6': 'Mago',
            '8': 'Sombra', '10': 'Sabio', '11': 'Dragón', '12': 'Soldado',
        }
        
        if limite:
            cartas_data = cartas_data[:limite]
        
        total = len(cartas_data)
        contador = 0
        errores = 0
        
        for i, carta_data in enumerate(cartas_data, 1):
            try:
                # Obtener expansión
                expansion = Expansion.objects.filter(
                    tcg=tcg,
                    id_externo=str(carta_data.get('edition'))
                ).first()
                
                if not expansion:
                    errores += 1
                    if errores <= 5:
                        self.stdout.write(self.style.ERROR(f'  ❌ Expansión no encontrada para carta {carta_data.get("name")}'))
                    continue
                
                # Tipo de carta
                tipo_codigo = carta_data.get('type', '1')
                tipo_carta, _ = TipoCarta.objects.get_or_create(
                    id_externo=f"mitos_tipo_{tipo_codigo}",
                    defaults={
                        'tcg': tcg,
                        'nombre': TIPO_MAP.get(tipo_codigo, 'Aliado'),
                        'codigo': tipo_codigo,
                    }
                )
                
                # Raza (solo la primera si hay múltiples)
                raza = None
                if carta_data.get('races') and len(carta_data['races']) > 0:
                    raza_id = carta_data['races'][0]
                    raza, _ = Raza.objects.get_or_create(
                        id_externo=f"mitos_raza_{raza_id}",
                        defaults={
                            'tcg': tcg,
                            'nombre': RAZA_MAP.get(raza_id, f'Raza {raza_id}'),
                        }
                    )
                
                # Rareza
                rareza_codigo = carta_data.get('rarity', '0')
                rareza_nombre = RAREZA_MAP.get(rareza_codigo, 'Común')
                
                # Crear carta
                carta, created = Carta.objects.update_or_create(
                    id_externo=str(carta_data['id']),
                    defaults={
                        'tcg': tcg,
                        'slug': carta_data.get('slug', ''),
                        'nombre': carta_data.get('name', 'Sin nombre').title(),
                        'numero_carta': str(carta_data.get('edid', '')),
                        'expansion': expansion,
                        'tipo_carta': tipo_carta,
                        'raza': raza,
                        'habilidad': carta_data.get('ability', ''),
                        'texto_sabor': carta_data.get('flavour', ''),
                        'costo': carta_data.get('cost', 0),
                        'fuerza': carta_data.get('damage'),
                        'rareza': rareza_nombre,
                        'url_imagen': carta_data.get('image', ''),
                    }
                )
                
                contador += 1
                
                # Mostrar progreso cada 100 cartas
                if contador % 100 == 0:
                    porcentaje = (contador / total) * 100
                    self.stdout.write(f'  📊 {contador}/{total} ({porcentaje:.1f}%)')
                
            except Exception as e:
                errores += 1
                if errores <= 5:
                    self.stdout.write(self.style.ERROR(f'  ❌ Error en carta: {str(e)}'))
        
        self.stdout.write(self.style.SUCCESS(f'\n✅ {contador} cartas importadas'))
        if errores > 0:
            self.stdout.write(self.style.WARNING(f'⚠️  {errores} errores en cartas'))

    def mostrar_estadisticas(self, tcg):
        """Muestra estadísticas finales"""
        self.stdout.write('\n' + '='*60)
        self.stdout.write(self.style.SUCCESS('📊 ESTADÍSTICAS FINALES'))
        self.stdout.write('='*60)
        
        expansiones = Expansion.objects.filter(tcg=tcg).count()
        cartas = Carta.objects.filter(tcg=tcg).count()
        tipos = TipoCarta.objects.filter(tcg=tcg).count()
        razas = Raza.objects.filter(tcg=tcg).count()
        
        self.stdout.write(f'📦 Expansiones: {expansiones}')
        self.stdout.write(f'🎴 Cartas: {cartas}')
        self.stdout.write(f'🎭 Tipos: {tipos}')
        self.stdout.write(f'🐉 Razas: {razas}')
        self.stdout.write('='*60 + '\n')