import utils.character
import random

class BlueSquare(utils.character.Character):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            animations=[
                utils.character.Animation(
                    "idle",
                    frames=[
                        utils.character.AnimationFrame(filename="blue_square/blink_0001.png", duration=2500),
                    ]
                ),
                utils.character.Animation(
                    "blink",
                    frames=[
                        utils.character.AnimationFrame(filename="blue_square/blink_0001.png"),
                        utils.character.AnimationFrame(filename="blue_square/blink_0002.png", duration=100),
                        utils.character.AnimationFrame(filename="blue_square/blink_0003.png", duration=100),
                        utils.character.AnimationFrame(filename="blue_square/blink_0004.png"),
                        utils.character.AnimationFrame(filename="blue_square/blink_0001.png", duration=4000),
                    ]
                ),
                utils.character.Animation(
                    "blink_an_eye",
                    frames=[
                        utils.character.AnimationFrame(filename="blue_square/blink_an_eye_0001.png"),
                        utils.character.AnimationFrame(filename="blue_square/blink_an_eye_0002.png", duration=100),
                        utils.character.AnimationFrame(filename="blue_square/blink_an_eye_0003.png", duration=100),
                        utils.character.AnimationFrame(filename="blue_square/blink_an_eye_0004.png"),
                        utils.character.AnimationFrame(filename="blue_square/blink_an_eye_0001.png", duration=4000),
                    ]
                ),
                utils.character.Animation(
                    "look_up",
                    frames=[
                        utils.character.AnimationFrame(filename="blue_square/look_up_0001.png"),
                        utils.character.AnimationFrame(filename="blue_square/look_up_0002.png", duration=100),
                        utils.character.AnimationFrame(filename="blue_square/look_up_0003.png", duration=2000),
                        utils.character.AnimationFrame(filename="blue_square/look_up_0004.png", duration=100),
                        utils.character.AnimationFrame(filename="blue_square/look_up_0001.png", duration=4000),
                    ]
                ),
                utils.character.Animation(
                    "move_eyebrow",
                    frames=[
                        utils.character.AnimationFrame(filename="blue_square/move_eyebrow_0001.png"),
                        utils.character.AnimationFrame(filename="blue_square/move_eyebrow_0002.png", duration=250),
                        utils.character.AnimationFrame(filename="blue_square/move_eyebrow_0003.png", duration=2000),
                        utils.character.AnimationFrame(filename="blue_square/move_eyebrow_0004.png", duration=100),
                        utils.character.AnimationFrame(filename="blue_square/move_eyebrow_0001.png", duration=4000),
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
            "idle": 60,
            "blink": 30,
            "blink_an_eye": 2,
            "move_eyebrow": 2,
            "look_up": 1
        }

        animation_name = weighted_choice(animations)

        self.play_animation(
            animation_name,
            on_finish=lambda: self.after(200, self.start)
        )



