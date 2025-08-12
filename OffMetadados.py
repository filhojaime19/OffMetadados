import telebot
from flask import Flask, request
import os
import tempfile
import PyPDF2
from io import BytesIO

app = Flask(__name__)
bot = telebot.TeleBot("7956028096:AAEixmRMSWog42AhAQoenDyAgpGzZsNoLU8")

@bot.message_handler(commands=['start'])
def start(message):
    text = """
🧹 <b>Bot Removedor de Metadados (Versão Gratuita)</b>

✅ Funcionalidades gratuitas:
• Remove metadados de PDFs pequenos
• Remove metadados de arquivos de texto
• Limite: 5MB por arquivo
• Processamento rápido

⚠️ Limitações:
• Apenas arquivos pequenos (5MB)
• Sem armazenamento permanente
• Processamento básico

/enviar - Para começar
"""
    bot.send_message(message.chat.id, text, parse_mode='HTML')

@bot.message_handler(commands=['enviar'])
def enviar(message):
    bot.send_message(message.chat.id, "📤 Envie um PDF ou arquivo de texto para remover metadados!")

@bot.message_handler(content_types=['document'])
def handle_document(message):
    try:
        # Verificar tamanho (limite 5MB para versão gratuita)
        if message.document.file_size > 5 * 1024 * 1024:
            bot.send_message(message.chat.id, "❌ Arquivo muito grande. Limite gratuito: 5MB")
            return
            
        # Verificar tipo de arquivo
        mime_type = message.document.mime_type or ""
        
        if "pdf" in mime_type:
            process_pdf(message)
        elif "text" in mime_type:
            process_text(message)
        else:
            bot.send_message(message.chat.id, "❌ Formato não suportado. Use PDF ou arquivos de texto.")
            
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Erro: {str(e)}")

def process_pdf(message):
    try:
        bot.send_message(message.chat.id, "⏳ Processando PDF...")
        
        # Baixar arquivo
        file_info = bot.get_file(message.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        # Remover metadados básicos
        pdf_reader = PyPDF2.PdfReader(BytesIO(downloaded_file))
        pdf_writer = PyPDF2.PdfWriter()
        
        # Copiar páginas sem metadados
        for page in pdf_reader.pages:
            pdf_writer.add_page(page)
        
        # Criar PDF limpo
        output = BytesIO()
        pdf_writer.write(output)
        output.seek(0)
        
        # Enviar PDF limpo
        bot.send_document(
            message.chat.id,
            ('clean_' + message.document.file_name, output),
            caption="✅ Metadados removidos! Arquivo limpo."
        )
        
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Erro ao processar PDF: {str(e)}")

def process_text(message):
    try:
        bot.send_message(message.chat.id, "⏳ Processando texto...")
        
        # Baixar arquivo
        file_info = bot.get_file(message.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        # Converter para string e limpar (processamento básico)
        text_content = downloaded_file.decode('utf-8', errors='ignore')
        
        # Remover possíveis metadados simples
        clean_text = '\n'.join(line.strip() for line in text_content.splitlines() if line.strip())
        
        # Enviar texto limpo
        bot.send_document(
            message.chat.id,
            ('clean_' + message.document.file_name, clean_text),
            caption="✅ Metadados removidos! Arquivo limpo."
        )
        
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Erro ao processar texto: {str(e)}")

# Webhook routes
@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        json_str = request.get_data().decode('UTF-8')
        update = telebot.types.Message.de_json(json_str)
        bot.process_new_updates([update])
        return 'OK', 200
    except Exception as e:
        print(f"Webhook error: {e}")
        return 'Error', 500

@app.route('/')
def home():
    return "🧹 Bot Removedor de Metadados está online!"

if __name__ == '__main__':
    # Configurar webhook
    RENDER_URL = os.environ.get('RENDER_EXTERNAL_URL')
    if RENDER_URL:
        webhook_url = f"{RENDER_URL}/webhook"
        try:
            bot.remove_webhook()
            bot.set_webhook(url=webhook_url)
            print(f"Webhook configured: {webhook_url}")
        except Exception as e:
            print(f"Webhook setup error: {e}")
    
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))