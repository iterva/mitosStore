import requests
import json
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Inspecciona la estructura de la API de Mitos sin importar'

    def add_arguments(self, parser):
        parser.add_argument(
            '--url',
            type=str,
            default='https://api.myl.cl/cards',
            help='URL de la API de Mitos',
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('\n🔍 Inspeccionando API de Mitos y Leyendas...\n')
        )
        
        url = options['url']
        self.stdout.write(f'📥 Descargando desde: {url}\n')
        
        try:
            response = requests.get(url, timeout=30)
            
            # Mostrar información de la respuesta HTTP
            self.stdout.write('='*70)
            self.stdout.write(self.style.SUCCESS('🌐 INFORMACIÓN DE LA RESPUESTA HTTP'))
            self.stdout.write('='*70)
            self.stdout.write(f'Status Code: {response.status_code}')
            self.stdout.write(f'Content-Type: {response.headers.get("Content-Type")}')
            self.stdout.write(f'Content-Length: {response.headers.get("Content-Length")} bytes')
            self.stdout.write('')
            
            response.raise_for_status()
            
            # Intentar parsear como JSON
            datos = response.json()
            
            self.stdout.write(self.style.SUCCESS('✅ Datos descargados correctamente\n'))
            
            # Mostrar TODO el JSON (solo primeros 5000 caracteres)
            self.stdout.write('='*70)
            self.stdout.write(self.style.SUCCESS('📄 RESPUESTA COMPLETA (Primeros 5000 caracteres)'))
            self.stdout.write('='*70)
            json_completo = json.dumps(datos, indent=2, ensure_ascii=False)
            self.stdout.write(json_completo[:5000])
            if len(json_completo) > 5000:
                self.stdout.write('\n... (truncado)')
            self.stdout.write('')
            
            # Mostrar estructura principal
            self.stdout.write('='*70)
            self.stdout.write(self.style.SUCCESS('📊 ESTRUCTURA PRINCIPAL'))
            self.stdout.write('='*70)
            
            self.stdout.write(f'🔑 Claves principales: {list(datos.keys())}\n')
            
            # Analizar cada clave
            for clave, valor in datos.items():
                self.stdout.write(f'\n📌 "{clave}":')
                self.stdout.write(f'   Tipo: {type(valor).__name__}')
                self.stdout.write(f'   Valor: {valor}')
                
                if isinstance(valor, list):
                    self.stdout.write(f'   Cantidad de elementos: {len(valor)}')
                elif isinstance(valor, dict):
                    self.stdout.write(f'   Claves: {list(valor.keys())}')
            
            # Guardar TODO el JSON en un archivo
            self.stdout.write('\n' + '='*70)
            self.stdout.write(self.style.SUCCESS('💾 GUARDANDO RESPUESTA COMPLETA'))
            self.stdout.write('='*70)
            
            with open('respuesta_completa_api.json', 'w', encoding='utf-8') as f:
                json.dump(datos, f, indent=2, ensure_ascii=False)
            
            self.stdout.write(self.style.SUCCESS('✅ Respuesta completa guardada en: respuesta_completa_api.json'))
            
            # Si hay error, mostrarlo claramente
            if 'status' in datos and datos['status'] == 'error':
                self.stdout.write('\n' + '='*70)
                self.stdout.write(self.style.ERROR('❌ LA API DEVOLVIÓ UN ERROR'))
                self.stdout.write('='*70)
                self.stdout.write(f'Status: {datos.get("status")}')
                self.stdout.write(f'Code: {datos.get("code")}')
                self.stdout.write(f'Message: {datos.get("message", "No message")}')
                self.stdout.write('')
            
            self.stdout.write('\n' + '='*70 + '\n')
            
        except requests.exceptions.RequestException as e:
            self.stdout.write(self.style.ERROR(f'\n❌ Error de conexión: {e}'))
        except json.JSONDecodeError as e:
            self.stdout.write(self.style.ERROR(f'\n❌ Error al parsear JSON: {e}'))
            self.stdout.write('\n📄 Contenido raw de la respuesta:')
            self.stdout.write(response.text[:2000])
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'\n❌ Error: {e}'))
            import traceback
            self.stdout.write(traceback.format_exc())