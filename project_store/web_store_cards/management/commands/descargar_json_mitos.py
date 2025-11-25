import requests
import json
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Descarga el JSON de cartas de Mitos desde tcgx.cl'

    def add_arguments(self, parser):
        parser.add_argument(
            '--url',
            type=str,
            default='https://cards.tcgx.cl/6663ed647f7989318879ca12ac1c897b.json',
            help='URL del JSON de cartas',
        )
        parser.add_argument(
            '--output',
            type=str,
            default='cartas_mitos.json',
            help='Nombre del archivo de salida',
        )

    def handle(self, *args, **options):
        url = options['url']
        output = options['output']
        
        self.stdout.write(self.style.SUCCESS('\n📥 Descargando JSON de Mitos y Leyendas...\n'))
        self.stdout.write(f'🌐 URL: {url}')
        self.stdout.write(f'💾 Archivo destino: {output}\n')
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'application/json',
                'Origin': 'https://dev.tcgx.cl',
                'Referer': 'https://dev.tcgx.cl/',
            }
            
            self.stdout.write('⏳ Descargando...')
            response = requests.get(url, headers=headers, timeout=60)
            response.raise_for_status()
            
            datos = response.json()
            
            self.stdout.write(self.style.SUCCESS('\n✅ DESCARGA EXITOSA'))
            self.stdout.write(f'📊 Tamaño: {len(response.content):,} bytes')
            self.stdout.write(f'🔑 Claves: {list(datos.keys())}')
            
            if 'editions' in datos:
                self.stdout.write(f'📦 Ediciones: {len(datos["editions"])}')
            
            if 'cards' in datos:
                self.stdout.write(f'🎴 Cartas: {len(datos["cards"])}')
            
            with open(output, 'w', encoding='utf-8') as f:
                json.dump(datos, f, indent=2, ensure_ascii=False)
            
            self.stdout.write(self.style.SUCCESS(f'\n✅ Guardado en: {output}\n'))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'\n❌ Error: {e}'))