import random
from django.core.management.base import BaseCommand
from core.models import Manga, Tag

class Command(BaseCommand):
    help = 'Seed demo manga data with views, bookmarks, and popularity score'

    def handle(self, *args, **options):
        # Clear existing data
        Manga.objects.all().delete()
        Tag.objects.all().delete()

        # List of demo mangas
        mangas = [
            {
                "title": "Solo Leveling",
                "author": "Chugong",
                "description": "Sung Jin-Woo, the world's weakest hunter, gains powers that defy logic.",
                "thumbnail": "solo_leveling.jpg",
                "tags": ["Action", "Fantasy", "Leveling"]
            },
            {
                "title": "One Piece",
                "author": "Eiichiro Oda",
                "description": "Monkey D. Luffy and his crew sail the seas in search of the One Piece treasure.",
                "thumbnail": "one_piece.jpg",
                "tags": ["Adventure", "Comedy", "Fantasy"]
            },
            {
                "title": "Chainsaw Man",
                "author": "Tatsuki Fujimoto",
                "description": "Denji, a devil hunter with a chainsaw demon, battles for survival and dreams.",
                "thumbnail": "chainsaw_man.jpg",
                "tags": ["Action", "Horror", "Dark Fantasy"]
            },
            {
                "title": "Attack on Titan",
                "author": "Hajime Isayama",
                "description": "In a world ruled by Titans, Eren Yeager vows to destroy them all.",
                "thumbnail": "aot.jpg",
                "tags": ["Drama", "Action", "Survival"]
            },
            {
                "title": "My Hero Academia",
                "author": "Kohei Horikoshi",
                "description": "Izuku Midoriya trains to become a hero in a world where most have superpowers.",
                "thumbnail": "mha.jpg",
                "tags": ["Action", "School", "Superhero"]
            },
            {
                "title": "Demon Slayer",
                "author": "Koyoharu Gotouge",
                "description": "Tanjiro fights demons to save his sister and avenge his family.",
                "thumbnail": "demon_slayer.jpg",
                "tags": ["Action", "Adventure", "Supernatural"]
            },
            {
                "title": "Death Note",
                "author": "Tsugumi Ohba",
                "description": "A high school student gains a notebook that kills anyone whose name is written in it.",
                "thumbnail": "death_note.jpg",
                "tags": ["Mystery", "Psychological", "Supernatural"]
            },
            {
                "title": "Naruto",
                "author": "Masashi Kishimoto",
                "description": "Naruto Uzumaki dreams of becoming the strongest ninja and leader of his village.",
                "thumbnail": "naruto.jpg",
                "tags": ["Action", "Adventure", "Martial Arts"]
            },
            {
                "title": "Tokyo Revengers",
                "author": "Ken Wakui",
                "description": "Takemichi travels back in time to save his ex-girlfriend from a tragic fate.",
                "thumbnail": "tokyo_revengers.jpg",
                "tags": ["Action", "Drama", "Time Travel"]
            },
            {
                "title": "Bleach",
                "author": "Tite Kubo",
                "description": "Ichigo Kurosaki gains the powers of a Soul Reaper to protect the living world.",
                "thumbnail": "bleach.jpg",
                "tags": ["Action", "Supernatural", "Adventure"]
            },
            {
                "title": "Jujutsu Kaisen",
                "author": "Gege Akutami",
                "description": "Yuji Itadori becomes host to a powerful curse while joining a school of sorcerers.",
                "thumbnail": "jujutsu_kaisen.jpg",
                "tags": ["Action", "Supernatural", "Dark Fantasy"]
            },
            {
                "title": "Black Clover",
                "author": "Yūki Tabata",
                "description": "Asta, born without magic, strives to become the Wizard King.",
                "thumbnail": "black_clover.jpg",
                "tags": ["Action", "Fantasy", "Adventure"]
            },
            {
                "title": "Fairy Tail",
                "author": "Hiro Mashima",
                "description": "Lucy joins a powerful guild and teams up with Natsu on magical adventures.",
                "thumbnail": "fairy_tail.jpg",
                "tags": ["Adventure", "Action", "Magic"]
            },
            {
                "title": "Hunter x Hunter",
                "author": "Yoshihiro Togashi",
                "description": "Gon Freecss becomes a hunter to find his father and explores a dangerous world.",
                "thumbnail": "hunter_x_hunter.jpg",
                "tags": ["Adventure", "Fantasy", "Action"]
            },
            {
                "title": "Blue Lock",
                "author": "Muneyuki Kaneshiro",
                "description": "Japan launches a brutal program to create the world’s greatest striker.",
                "thumbnail": "blue_lock.jpg",
                "tags": ["Sports", "Psychological", "Drama"]
            },

            {
        "title": "Vinland Saga",
        "author": "Makoto Yukimura",
        "description": "A young Viking warrior seeks revenge and explores the meaning of true strength.",
        "thumbnail": "vinland_saga.jpg",
        "tags": ["Action", "Historical", "Adventure"]
    },
    {
        "title": "Made in Abyss",
        "author": "Akihito Tsukushi",
        "description": "A girl descends into a vast mysterious pit searching for her mother.",
        "thumbnail": "made_in_abyss.jpg",
        "tags": ["Adventure", "Fantasy", "Mystery"]
    },
    {
        "title": "Mob Psycho 100",
        "author": "ONE",
        "description": "A psychic teenager tries to live a normal life while controlling his immense powers.",
        "thumbnail": "mob_psycho_100.jpg",
        "tags": ["Action", "Comedy", "Supernatural"]
    },
    {
        "title": "The Promised Neverland",
        "author": "Kaiu Shirai",
        "description": "Orphans uncover the dark secret behind their idyllic orphanage and plot escape.",
        "thumbnail": "promised_neverland.jpg",
        "tags": ["Mystery", "Thriller", "Sci-Fi"]
    },
    {
        "title": "Dr. Stone",
        "author": "Riichiro Inagaki",
        "description": "After humanity is petrified, a genius boy sets out to rebuild civilization.",
        "thumbnail": "dr_stone.jpg",
        "tags": ["Adventure", "Science", "Post-apocalyptic"]
    },
    {
        "title": "Tokyo Ghoul",
        "author": "Sui Ishida",
        "description": "A college student struggles with his transformation into a half-ghoul monster.",
        "thumbnail": "tokyo_ghoul.jpg",
        "tags": ["Action", "Horror", "Supernatural"]
    },
    {
        "title": "Soul Eater",
        "author": "Atsushi Ohkubo",
        "description": "Students train to become Death Scythes in a school that battles evil souls.",
        "thumbnail": "soul_eater.jpg",
        "tags": ["Action", "Supernatural", "Comedy"]
    }
        ]

        for data in mangas:
            tag_objects = []
            for tag_name in data["tags"]:
                tag_obj, _ = Tag.objects.get_or_create(name=tag_name)
                tag_objects.append(tag_obj)

            # Random sample counts
            view_count = random.randint(1000, 100000)
            bookmark_count = random.randint(100, 10000)

            manga = Manga.objects.create(
                title=data["title"],
                author=data["author"],
                description=data["description"],
                thumbnail=f"manga_thumbnails/{data['thumbnail']}",
                view_count=view_count,
                bookmark_count=bookmark_count,
            )
            manga.tags.set(tag_objects)

            # Calculate and save popularity score (assuming method exists)
            manga.update_popularity()

        self.stdout.write(self.style.SUCCESS(f"✅ Seeded {len(mangas)} demo manga with thumbnails, views, bookmarks, and popularity!"))
