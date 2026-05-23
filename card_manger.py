import json
import os


class Card:
    def __init__(self, card_id, name, card_type, cost, value, description):
        self.id = card_id
        self.name = name
        self.type = card_type
        self.cost = cost
        self.value = value
        self.description = description

    def __str__(self):
                      
        return f"[{self.cost}费] {self.name} - {self.description}"


class CardManager:
    def __init__(self):
        self.card_pool = {}
        self.load_cards_from_json()

    def load_cards_from_json(self):
                                           
        base_path = os.path.dirname(os.path.dirname(__file__))
        json_path = os.path.join(base_path, "data", "cards_db.json")

        try:
            with open(json_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                for item in data['cards']:
                    new_card = Card(
                        card_id=item['id'],
                        name=item['name'],
                        card_type=item['type'],
                        cost=item['cost'],
                        value=item['value'],
                        description=item['description']
                    )
                                          
                    self.card_pool[new_card.id] = new_card
            print("系统提示：卡牌数据库加载成功！")
        except FileNotFoundError:
            print(f"错误：找不到文件 {json_path}")


                                            
                     
                                            
if __name__ == "__main__":
    manager = CardManager()
    for card_id, card_obj in manager.card_pool.items():
        print(card_obj)