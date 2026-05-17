from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

AUTOMATO = {
    'INICIO': {
        'nome': 'Ilha Inicial',
        'transicoes': {'A': 'ILHA_CAVEIRA', 'B': 'ENSEADA_CONTRABANDOS', 'C': 'ILHA_MORTOS'}
    },
    'ILHA_MORTOS': {
        'nome': 'Ilha dos Mortos',
        'transicoes': {'A': 'INICIO', 'B': 'BAIA_NAUFRAGIO', 'C': 'ILHA_CAVEIRA'}
    },
    'BAIA_NAUFRAGIO': {
        'nome': 'Baía do Naufrágio',
        'transicoes': {'A': 'MORRO_MOSQUETES', 'B': 'ENSEADA_CONTRABANDOS', 'C': 'ILHA_MORTOS'}
    },
    'MORRO_MOSQUETES': {
        'nome': 'Morro dos Mosquetes',
        'transicoes': {'A': 'ILHA_CAVEIRA', 'B': 'INICIO', 'C': 'ILHA_CRUCES'}
    },
    'ILHA_CRUCES': {
        'nome': 'Ilha Cruces',
        'transicoes': {'A': 'MORRO_MOSQUETES', 'B': 'ILHA_AMOTINADOS', 'C': 'ENSEADA_CONTRABANDOS'}
    },
    'ILHA_AMOTINADOS': {
        'nome': 'Ilha dos Amotinados',
        'transicoes': {'A': 'BAIA_NAUFRAGIO', 'B': 'ILHA_CRUCES', 'C': 'ILHA_PIRATAS'}
    },
    'ILHA_PIRATAS': {
        'nome': 'Ilha dos Piratas',
        'transicoes': {'A': 'ILHA_TESOURO', 'B': 'ILHA_AMOTINADOS', 'C': 'INICIO'}
    },
    'ENSEADA_CONTRABANDOS': {
        'nome': 'Enseada dos Contrabandos',
        'transicoes': {'A': 'ILHA_MORTOS', 'B': 'ILHA_CAVEIRA', 'C': 'INICIO'}
    },
    'ILHA_CAVEIRA': {
        'nome': 'Ilha da Caveira',
        'transicoes': {'A': 'ENSEADA_CONTRABANDOS', 'B': 'INICIO', 'C': 'ILHA_MORTOS'}
    },
    'ILHA_TESOURO': {
        'nome': 'Ilha do Tesouro',
        'transicoes': {}
    }
}

FITA_CORRETA = "CBACBCA"
user_data = {} 

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    args = context.args
    
    if not args:
        await update.message.reply_text("❌ Escaneie um QR Code válido na escola para interagir!")
        return

    ilha_lida = args[0].upper()
    
    if user_id not in user_data:
        if ilha_lida == 'INICIO':
            user_data[user_id] = {'estado': 'INICIO'}
        else:
            await update.message.reply_text("❌ Você não pode pular etapas! Comece escaneando o código da Ilha Inicial.")
            return

    if ilha_lida != user_data[user_id]['estado']:
        nome_esperado = AUTOMATO[user_data[user_id]['estado']]['nome']
        await update.message.reply_text(f"❌ Caminho inválido! O autômato diz que você deveria estar em: {nome_esperado}.")
        return

    if ilha_lida == 'ILHA_TESOURO':
        mensagem_final = (
            "🏴‍☠️ Você chegou à Ilha do Tesouro!\n\n"
            "Para destrancar o baú, digite a sequência exata (Fita do Autômato) com o MENOR percurso possível para chegar aqui:"
        )
        await update.message.reply_text(mensagem_final, reply_markup=ReplyKeyboardRemove())
        return

    nome_atual = AUTOMATO[ilha_lida]['nome']
    opcoes = ['A', 'B', 'C']
    markup = ReplyKeyboardMarkup([opcoes], one_time_keyboard=True, resize_keyboard=True)
    
    await update.message.reply_text(
        f"📍 Você está na {nome_atual}.\nEscolha sua próxima rota no teclado:",
        reply_markup=markup
    )

async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    texto = update.message.text.strip().upper()

    if user_id not in user_data: 
        return

    estado_atual = user_data[user_id]['estado']

    if estado_atual == 'ILHA_TESOURO':
        if texto == FITA_CORRETA:
            await update.message.reply_text("🎉 parabéns você ganhou! O tesouro é seu!")
            # Remove o usuário para permitir que ele jogue novamente do zero, se quiser
            del user_data[user_id]
        else:
            await update.message.reply_text("❌ Código incorreto. O baú continua trancado.\nDigite novamente a sequência correta:")
        return

    transicoes = AUTOMATO[estado_atual]['transicoes']
    
    if texto in transicoes:
        proximo_estado = transicoes[texto]
        nome_proxima_ilha = AUTOMATO[proximo_estado]['nome']
        
        user_data[user_id]['estado'] = proximo_estado
        
        await update.message.reply_text(
            f"Siga para {nome_proxima_ilha} e escaneie o código da ilha.",
            reply_markup=ReplyKeyboardRemove()
        )
    else:
        await update.message.reply_text("⚠️ Por favor, escolha apenas A, B ou C utilizando os botões.")

def main():
    token = "digite seu token"
    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder))

    print("🏴‍☠️ Bot do Autômato rodando... Pressione Ctrl+C para encerrar.")
    app.run_polling()

if __name__ == '__main__':
    main()