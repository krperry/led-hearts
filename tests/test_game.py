"""The rules of Hearts, the computer's play, and the table."""
import random

import pygame
import pytest
from helpers import heard, make_app, run_for

from cardplay import BETWEEN
from cards import Card, cards
from game import (OPENING, PASS, QUEEN_OF_SPADES, Hearts, Rules, allowed,
                  with_moon, worth)
from main import App
from players import OVER
from tricks import PLAY

DECK = [Card(rank, suit) for suit in "SHDC" for rank in range(2, 15)]


def short(some):
    return " ".join(c.short for c in some)


# ---- which cards are allowed ---------------------------------------------
@pytest.mark.parametrize("hand, trick, broken, first, good", (
    ("2C 5C AH", "", False, True, "2C"),
    ("5C KC AH", "2C", False, True, "5C KC"),
    ("5D AH QS", "2C", False, True, "5D"),               # no points yet
    ("5H AH QS", "2C", False, True, "5H AH QS"),         # nothing else
    ("5D AH QS", "2C", False, False, "5D AH QS"),
    ("5D AH QS", "", False, False, "5D QS"),
    ("5D AH QS", "", True, False, "5D AH QS"),
    ("5H AH", "", False, False, "5H AH"),                # only hearts
    ("5D 6D AH", "KD", True, False, "5D 6D")))
def test_legal_cards(hand, trick, broken, first, good):
    table = [(1, c) for c in cards(trick)]
    assert short(allowed(cards(hand), table, broken, first)) == good


def test_what_cards_are_worth():
    assert sum(worth(c) for c in DECK) == 26
    assert sum(worth(c, jack=True) for c in DECK) == 16
    assert worth(QUEEN_OF_SPADES) == 13 and worth(cards("KS")[0]) == 0


def test_shooting_the_moon():
    assert with_moon([0, 26, 0, 0], [0, 26, 0, 0]) == [26, 0, 26, 26]
    assert with_moon([1, 25, 0, 0], [1, 25, 0, 0]) == [1, 25, 0, 0]
    # with the jack, which somebody else took
    assert with_moon([-10, 26, 0, 0], [0, 26, 0, 0]) == [16, 0, 26, 26]


# ---- passing and playing -------------------------------------------------
def test_the_ways_to_pass():
    game = Hearts(humans=(0, 1, 2, 3), seed=1)
    for way, step in (("left", 1), ("right", 3), ("across", 2),
                      ("hold", 0), ("left", 1)):
        assert game.way == way
        if way == "hold":
            assert game.state == PLAY
        else:
            before = [hand[:] for hand in game.hands]
            for seat in range(4):
                assert game.actor == seat and game.state == PASS
                assert not game.give(before[seat][:2])
                assert not game.give(before[(seat + 1) % 4][:3])
                game.give(before[seat][:3])
            for seat in range(4):
                assert set(before[seat][:3]) <= set(
                    game.hands[(seat + step) % 4])
                assert len(game.hands[seat]) == 13
        assert OPENING in game.hands[game.due]
        game.new_round()


def test_the_first_card_is_the_two_of_clubs():
    game = Hearts(Rules(passing=False), (0, 1, 2, 3), 3)
    other = next(c for c in game.hands[game.due] if c != OPENING)
    assert not game.play(other)
    assert game.play(OPENING)


def play_all(game):
    seen = []
    game.AT_ONCE = True
    for _ in range(4000):
        if game.state in (BETWEEN, OVER):
            break
        game.update(0.03)
        seen += [e[2] for e in game.take_events() if e[0] == "played"]
    assert sorted(seen) == sorted(DECK)          # each card just once
    return game


@pytest.mark.parametrize("level", (0, 1))
def test_a_hand_keeps_to_the_rules(level):
    for seed in range(4):
        game = play_all(Hearts(humans=(), seed=seed, level=level, pace=0.01))
        assert sum(game.hearts) == 26 and len(game.history) == 13
        assert sum(game.scores) in (26, 78)
        broken = False
        for number, trick in enumerate(game.history):
            led = trick[0][1].suit
            if led == "H" and not broken:        # only hearts were left
                rest = [c for t in game.history[number:] for s, c in t
                        if s == trick[0][0]]
                assert {c.suit for c in rest} == {"H"}
            broken = broken or any(c.suit == "H" for _, c in trick)


def test_the_end_and_a_tie():
    def end(before, points):
        game = Hearts(humans=(0, 1, 2, 3), seed=1)
        game.scores, game.points, game.hearts = before, points, points
        game.play_over()
        return game
    game = end([90, 20, 30, 40], [13, 13, 0, 0])
    assert game.state == OVER and ("game over", 2) in game.events
    game = end([90, 20, 33, 40], [13, 13, 0, 0])
    assert game.state == BETWEEN and ("tie",) in game.events
    game = end([80, 20, 33, 40], [13, 13, 0, 0])
    assert game.state == BETWEEN and ("tie",) not in game.events


@pytest.mark.parametrize("level", (1, 2))
def test_the_computer_does_not_look(level):
    found = set()
    for swap in range(3):
        game = Hearts(Rules(passing=False), (), 5, level)
        game.AT_ONCE = True
        me = game.due
        others = [s for s in range(4) if s != me]
        game.play(OPENING)
        me = game.due
        others = [s for s in range(4) if s != me]
        hidden = [c for s in others for c in game.hands[s]]
        random.Random(swap).shuffle(hidden)
        for s in others:
            count = len(game.hands[s])
            game.hands[s], hidden = hidden[:count], hidden[count:]
        game.dice.seed(4)
        game.choose(me)
        if game.thoughts:
            game.tick()
        found.add(game.trick[1][1])
    assert len(found) == 1


# ---- at the table --------------------------------------------------------
@pytest.fixture
def app(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    return app


@pytest.mark.parametrize("line", [*App.PLAYS])
def test_every_game_starts_asks_and_draws(app, line):
    app.actions()[line]()
    run_for(app, 3, 0.05)
    for key in app.now.questions():
        app.key(key)
        assert len(app.spoken[-1]) > 4
    app.draw()
    app.key(pygame.K_ESCAPE)
    app.key(pygame.K_ESCAPE)
    assert app.page == "game" and app.count_in <= 0


def wait(app):
    for _ in range(3000):
        app.update(0.05)
        if not app.game.moving and not app.pending and (
                app.game.human_turn or app.game.state in (BETWEEN, OVER)):
            return
    pytest.fail("still moving")


def test_a_hand_by_ear_and_no_secrets(app):
    app.start_play("Hearts", 6)
    app.game.AT_ONCE = True
    g, known = app.game, set(app.game.hands[0])
    wait(app)
    app.key(pygame.K_RETURN)
    assert "0 are marked" in app.spoken[-1] and heard(app, "refused")
    for _ in range(3):
        app.key(pygame.K_SPACE)
        app.key(pygame.K_RIGHT)
    app.draw()
    app.key(pygame.K_RETURN)
    while g.state not in (BETWEEN, OVER):
        wait(app)
        if g.state != PLAY:
            break
        known |= set(g.hands[0]) | g.gone | {c for _, c in g.trick}
        for key in "htyslpr":
            app.key(ord(key))
        told = " ".join(t for t in app.spoken if "2 of clubs" not in t)
        assert not [c for c in DECK if c not in known and c.name in told]
        app.now.at = app.now.hand().index(app.now.legal()[0])
        app.key(pygame.K_RETURN)
        app.draw()
    wait(app)
    assert "Press Enter" in app.spoken[-1]
    app.key(pygame.K_RIGHT)                      # look at the tricks again
    assert app.spoken[-1].startswith("Trick 1.")
    app.key(pygame.K_LEFT)
    app.key(pygame.K_RETURN)
    assert g.round == 2


def test_two_players_hide_their_cards(app):
    app.start_play("Hearts, two players", 4)
    app.game.AT_ONCE = True
    g = app.game
    wait(app)
    assert not app.now.covered and g.actor == 0
    app.key(pygame.K_h)
    first = app.spoken[-1]
    for _ in range(3):
        app.key(pygame.K_SPACE)
        app.key(pygame.K_RIGHT)
    app.key(pygame.K_RETURN)
    wait(app)
    assert app.now.covered and g.actor == 2 and app.now.seat == 2
    for key in "hlr":
        app.key(ord(key))
        assert "Spades:" not in app.spoken[-1]
    app.draw()
    app.key(pygame.K_RETURN)
    app.key(pygame.K_h)
    assert "Spades:" in app.spoken[-1] and app.spoken[-1] != first


def test_the_options_do_not_change_the_classic_game(app):
    app.chosen["Points that end the game"] = "50"
    app.start_play("Hearts", 1)
    assert app.game.rules == Rules()
    app.set_option("Game type", "extended")
    app.start_play("Omnibus hearts", 1)
    assert app.game.rules == Rules(50, True)


def test_advice(app):
    app.start_play("Hearts with advice", 1)
    run_for(app, 1)
    app.key(pygame.K_a)
    assert "I would pass" in app.spoken[-1]
