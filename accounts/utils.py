from .models import ChatMessage

def get_bot_response(user_msg):
    chat = ChatMessage.objects.filter(city_name__icontains=user_msg).first()
    if chat:
        bot_reply = f"{chat.bot_response} Famous places: {chat.famous_places}. Approx visit price: ₹{chat.visit_price}"
        return bot_reply, chat.city_name, chat.famous_places, chat.visit_price
    else:
        bot_reply = "Sorry, I don't have info about that city."
        return bot_reply, None, None, None


