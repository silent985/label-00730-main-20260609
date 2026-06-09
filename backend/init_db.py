"""
数据库初始化脚本
"""
import sys
sys.path.insert(0, '.')

from app.core.database import engine, Base, SessionLocal
from app.core.security import get_password_hash
from app.models.user import User
from app.models.game import Game
from app.models.order import Order, OrderItem
from app.models.cart import CartItem
from app.models.log import OperationLog
from app.models.review import Review

def init_database():
    """初始化数据库"""
    print("正在创建数据库表...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # 修复旧数据中的绝对 URL（兼容已部署的数据库）
        games_to_fix = db.query(Game).filter(
            Game.cover_image.like("http://localhost%")
        ).all()
        if games_to_fix:
            print(f"正在修复 {len(games_to_fix)} 条游戏图片URL...")
            for game in games_to_fix:
                # 提取相对路径部分，如 /static/images/xxx.jpg
                import re
                match = re.search(r'(/static/images/.+)$', game.cover_image)
                if match:
                    game.cover_image = match.group(1)
            db.commit()
            print("图片URL修复完成！")

        # 检查是否已初始化
        admin = db.query(User).filter(User.username == "admin").first()
        if admin:
            print("数据库已初始化，跳过...")
            return
        
        print("正在创建管理员账户...")
        # 创建管理员
        admin = User(
            username="admin",
            email="admin@gamestore.com",
            hashed_password=get_password_hash("123456"),
            nickname="超级管理员",
            role="admin"
        )
        db.add(admin)
        
        # 创建测试用户
        test_user = User(
            username="user",
            email="user@gamestore.com",
            hashed_password=get_password_hash("123456"),
            nickname="测试玩家",
            role="user"
        )
        db.add(test_user)
        
        print("正在创建示例游戏...")
        # 创建示例游戏
        games = [
            Game(
                name="赛博朋克2077",
                description="在赛博朋克2077中，您将在夜之城这座权力、魅力和身体改造都无比重要的大都市中展开一段开放世界的冒险。您将扮演一名雇佣兵——V，追寻一种独一无二的植入体，那是获得永生的关键。",
                cover_image="/static/images/cyberpunk_2077.jpg",
                price=29800,
                original_price=39800,
                discount=0.75,
                category="角色扮演",
                developer="CD Projekt RED",
                publisher="CD Projekt",
                release_date="2020-12-10",
                rating=4.5,
                is_featured=True,
                stock=999
            ),
            Game(
                name="艾尔登法环",
                description="艾尔登法环是一款动作角色扮演游戏，由FromSoftware开发，万代南梦宫娱乐发行。游戏设定在一个被称为交界地的奇幻世界中。",
                cover_image="/static/images/elden_ring.jpg",
                price=29800,
                original_price=29800,
                discount=1.0,
                category="动作",
                developer="FromSoftware",
                publisher="万代南梦宫",
                release_date="2022-02-25",
                rating=4.9,
                is_featured=True,
                stock=888
            ),

            Game(
                name="荒野大镖客：救赎2",
                description="美国，1899年。当范德林帮一行因在西部小镇抢劫行动失手被迫逃亡，亚瑟·摩根和范德林帮成员们不得不四处逃窜、艰难求生。",
                cover_image="/static/images/rdr2.jpg",
                price=24900,
                original_price=29900,
                discount=0.83,
                category="动作",
                developer="Rockstar Games",
                publisher="Rockstar Games",
                release_date="2019-12-05",
                rating=4.8,
                is_featured=True,
                stock=666
            ),
            Game(
                name="GTA5",
                description="当一个街头骗子、一个退休银行劫匪和一个可怕的疯子发现自己被犯罪世界的可怕分子缠上时，他们必须进行一系列大胆的抢劫才能在这个无情的城市生存下去。",
                cover_image="/static/images/gta5.jpg",
                price=14900,
                original_price=19900,
                discount=0.75,
                category="动作",
                developer="Rockstar North",
                publisher="Rockstar Games",
                release_date="2015-04-14",
                rating=4.6,
                is_featured=True,
                stock=1500
            ),
            Game(
                name="巫师3：狂猎",
                description="您是利维亚的杰洛特，一名雇佣怪物杀手。您可以使用利剑与真正可怕的怪物战斗，也可以使用您久经沙场的法术和强大的魔法药水。",
                cover_image="/static/images/witcher3.jpg",
                price=14900,
                original_price=24900,
                discount=0.60,
                category="角色扮演",
                developer="CD Projekt RED",
                publisher="CD Projekt",
                release_date="2015-05-19",
                rating=4.9,
                is_featured=True,
                stock=2000
            ),
            Game(
                name="只狼：影逝二度",
                description="只狼：影逝二度是由FromSoftware开发的一款动作冒险游戏。游戏以日本战国时代为背景，玩家扮演一名忍者保护年轻的主人。",
                cover_image="/static/images/sekiro.jpg",
                price=26800,
                original_price=26800,
                discount=1.0,
                category="动作",
                developer="FromSoftware",
                publisher="Activision",
                release_date="2019-03-22",
                rating=4.8,
                stock=500
            ),
            Game(
                name="死亡搁浅",
                description="由小岛秀夫打造的开放世界动作游戏。在一个被神秘爆炸摧毁的未来美国，您扮演一名送货员，必须穿越荒凉的景观，重新连接孤立的城市和社区。",
                cover_image="/static/images/death_stranding.jpg",
                price=19800,
                original_price=29800,
                discount=0.66,
                category="动作",
                developer="小岛制作",
                publisher="索尼互动娱乐",
                release_date="2019-11-08",
                rating=4.3,
                stock=800
            ),
            Game(
                name="战神：诸神黄昏",
                description="克雷多斯和阿特柔斯必须前往九界探寻答案，同时阿萨神族正在准备一场预言中的战争，这场战争将终结世界。",
                cover_image="/static/images/gow_ragnarok.jpg",
                price=34800,
                original_price=34800,
                discount=1.0,
                category="动作",
                developer="圣莫尼卡工作室",
                publisher="索尼互动娱乐",
                release_date="2022-11-09",
                rating=4.9,
                stock=600
            ),
            Game(
                name="最终幻想16",
                description='在瓦利斯泽亚这片大陆上，人类在名为"母水晶"的巨大能量来源周围建造起国家。玩家将扮演克莱夫·罗斯菲尔德，踏上一段充满复仇与发现的旅程。',
                cover_image="/static/images/ff16.jpg",
                price=42800,
                original_price=42800,
                discount=1.0,
                category="角色扮演",
                developer="Square Enix",
                publisher="Square Enix",
                release_date="2023-06-22",
                rating=4.7,
                stock=400
            ),
            Game(
                name="星露谷物语",
                description="您继承了祖父在星露谷的老农场。带着一些旧工具和几枚硬币，您开始了新生活。您能学会在这片土地上生活并将这些杂草丛生的田野变成繁荣的家园吗？",
                cover_image="/static/images/stardew_valley.jpg",
                price=4800,
                original_price=4800,
                discount=1.0,
                category="模拟",
                developer="ConcernedApe",
                publisher="ConcernedApe",
                release_date="2016-02-26",
                rating=4.9,
                stock=5000
            )
        ]
        
        for game in games:
            db.add(game)
        
        db.commit()
        print("数据库初始化完成！")
        print("="*50)
        print("测试账号信息：")
        print("管理员：admin / 123456")
        print("普通用户：user / 123456")
        print("="*50)
        
    except Exception as e:
        print(f"初始化失败: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
