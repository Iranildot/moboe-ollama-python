import utils.character
import random

class BlueMedal(utils.character.Character):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            animations=[
                utils.character.Animation(
                    "idle",
                    frames=[
                        utils.character.AnimationFrame(filename="blue_medal/idle_0001.png", duration=2500),
                    ]
                ),
                utils.character.Animation(
                    "shine",
                    frames=[
                        utils.character.AnimationFrame(filename="blue_medal/idle_0001.png", duration=80),
                        utils.character.AnimationFrame(filename="blue_medal/shine_0001.png", duration=80),
                        utils.character.AnimationFrame(filename="blue_medal/shine_0002.png", duration=80),
                        utils.character.AnimationFrame(filename="blue_medal/shine_0003.png", duration=80),
                        utils.character.AnimationFrame(filename="blue_medal/shine_0004.png", duration=80),
                        utils.character.AnimationFrame(filename="blue_medal/shine_0005.png", duration=80),
                        utils.character.AnimationFrame(filename="blue_medal/shine_0006.png", duration=80),
                        utils.character.AnimationFrame(filename="blue_medal/shine_0007.png", duration=80),
                        utils.character.AnimationFrame(filename="blue_medal/shine_0008.png", duration=80),
                        utils.character.AnimationFrame(filename="blue_medal/idle_0001.png", duration=3000),
                    ]
                ),
            ],
            **kwargs
        )

        self.start()
    
    def start(self):

        def weighted_choice(items_with_weights):
            return random.choices(
                list(items_with_weights.keys()),
                weights=list(items_with_weights.values()),
                k=1
            )[0]

        animations = {
            "idle": 10,
            "shine": 1
        }

        animation_name = weighted_choice(animations)

        self.play_animation(
            animation_name,
            on_finish=lambda: self.after(200, self.start)
        )



