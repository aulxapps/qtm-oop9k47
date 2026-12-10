import CoreGraphics
import Foundation

/// The game's own "hello" pictures: two soft-toy props per premium game, made in the owner's ChatGPT for that game
/// (owner standing approval 10 Dec 2026, art/owner_approvals_2026-12-10_generated.json). When a game opens they rise
/// in once along the bottom edge, say hello and leave, so they never cover play for long. Pure: no SpriteKit/UIKit.
/// Checked by scripts/check_game_props.py and PoopMachineTests/GamePropsTests.swift.
enum GameProps {
    static let table: [String: [String]] = [
        "seedToFlower": ["obj_seedling_pot", "obj_flower_bud"],
        "wildlifeDiscovery": ["wildlifeDiscovery_eucalyptus_tree", "wildlifeDiscovery_pastel_outback"],
        "oceanLab": ["oceanLab_pastel_coral_reef", "obj_pearlescent_seashell"],
        "feelingsVillage": ["obj_stitched_comfort_heart", "feelingsVillage_cosy_cushion"],
        "recyclingCentre": ["obj_pastel_recycling_bin", "obj_recycled_paper_bundle"],
        "shadowTheatre": ["shadowTheatre_pastel_stage_curtain", "obj_plush_theatre_lamp"],
        "whatHappensNext": ["obj_pastel_domino_block", "obj_tipped_watering_can"],
        "oppositesAdventure": ["obj_open_plush_box", "obj_closed_plush_box"],
        "aroundTheWorld": ["obj_pastel_travel_suitcase", "obj_stitched_travel_passport"],
        "roadSafetyTown": ["roadSafetyTown_zebra_crossing", "obj_pastel_traffic_signal"],
        "memoryMansion": ["memoryMansion_plush_window_shutter", "obj_stitched_memory_key"],
        "musicalRainbow": ["obj_plush_rainbow_xylophone", "obj_pastel_musical_bell"],
        "animalDoctor": ["obj_plush_stethoscope", "obj_pastel_medical_bandage"],
        "pottyAdventure": ["obj_pastel_potty_step_stool", "obj_plush_soap_dispenser"],
        "healthyHabits": ["obj_plush_toothbrush", "obj_pastel_healthy_snack_plate"],
        "animalOrchestra": ["obj_plush_mini_trumpet", "obj_stitched_bongo_drums"],
        "buildARobot": ["obj_plush_robot_power_core", "obj_pastel_robot_spanner"],
        "wonderMachine": ["wonderMachine_plush_control_panel", "wonderMachine_pastel_output_capsule"],
        "animalKingdom": ["animalKingdom_plush_flowering_bush", "animalKingdom_pastel_magic_tree"],
        "oceanParadise": ["oceanParadise_plush_seaweed_cluster", "obj_pastel_underwater_treasure_chest"],
        "trainJourney": ["trainJourney_plush_railway_bridge", "trainJourney_pastel_tunnel"],
        "littleBakery": ["obj_plush_bakery_mixing_bowl", "obj_pastel_oven_mitt"],
        "myLittleDragon": ["obj_plush_dragon_food_bowl", "myLittleDragon_stitched_sleeping_blanket"],
        "constructionParadise": ["obj_plush_construction_hard_hat", "obj_stitched_toy_hammer"],
        "themePark": ["themePark_plush_ferris_wheel_gondola", "obj_pastel_theme_park_ticket"],
        "iceCreamFactory": ["obj_plush_waffle_cone", "obj_pastel_ice_cream_scooper"],
        "animalSpa": ["obj_plush_spa_brush", "obj_stitched_spa_towel"],
        "bubbleUniverse": ["obj_plush_bubble_wand", "obj_pastel_bubble_solution_bottle"],
        "squishyMonsterLand": ["obj_plush_monster_bow_tie", "obj_stitched_monster_gift_box"],
        "snowWonderland": ["obj_plush_snowman_scarf", "obj_pastel_wooden_sled"],
        "surpriseEggKingdom": ["obj_plush_surprise_egg_shell_half", "obj_stitched_surprise_egg_crown"],
        "miniatureAirport": ["miniatureAirport_plush_control_tower", "obj_stitched_airport_luggage_cart"],
        "interactiveDollhouse": ["interactiveDollhouse_plush_bedside_lamp", "obj_stitched_miniature_teapot"],
        "magicalBeach": ["obj_plush_sandcastle_bucket", "obj_stitched_pastel_sailboat"],
        "puppetTheatre": ["puppetTheatre_plush_stage_curtain", "obj_stitched_theatre_star"],
        "animalFashionStudio": ["obj_plush_fashion_beret", "animalFashionStudio_stitched_portrait_frame"],
        "robotWorkshop": ["obj_plush_robot_screwdriver", "robotWorkshop_pastel_diagnostic_panel"],
        "pirateIsland": ["obj_plush_pirate_treasure_map", "obj_stitched_pirate_hat"],
        "kineticSand": ["obj_plush_sand_star_mould", "obj_pastel_sand_roller"],
        "spaceStation": ["obj_plush_astronaut_helmet", "spaceStation_pastel_docking_module"],
        "fantasyCastle": ["fantasyCastle_plush_royal_gateway", "obj_stitched_royal_crown"],
        "happyFarm": ["obj_plush_farm_feed_sack", "obj_stitched_harvest_basket"],
        "musicalWaterPark": ["musicalWaterPark_plush_flower_fountain", "obj_pastel_floating_ring"],
        "toyWorkshop": ["obj_plush_toy_workshop_toolbox", "obj_stitched_stuffing_bundle"],
        "paintStudio": ["obj_plush_artist_paint_palette", "paintStudio_stitched_gallery_frame"]
    ]

    static func props(for gameID: String?) -> [String] { gameID.flatMap { table[$0] } ?? [] }

    /// Timing of the hello (seconds): in, hold, out. The same under Reduce Motion, only without movement.
    static let fadeIn: TimeInterval = 0.45
    static let hold: TimeInterval = 1.8
    static let fadeOut: TimeInterval = 0.4
    static var total: TimeInterval { fadeIn + hold + fadeOut }

    /// Longest side of each prop: a fifth of the short window side, between 90 and 200 pt.
    static func side(width W: CGFloat, height H: CGFloat) -> CGFloat { max(90, min(200, min(W, H) * 0.2)) }

    /// Centres of `count` props along the bottom edge (origin at the window centre, y up), evenly spaced inside the
    /// middle 70% of the width and lifted clear of the bottom inset, so nothing is cut off on any window shape.
    static func slots(width W: CGFloat, height H: CGFloat, bottomInset: CGFloat = 0, count: Int) -> [CGPoint] {
        guard count > 0, W > 0, H > 0 else { return [] }
        let s = side(width: W, height: H)
        let y = -H / 2 + bottomInset + 16 + s / 2
        let span = W * 0.7
        return (0..<count).map { i in
            let x = count == 1 ? 0 : -span / 2 + span * (CGFloat(i) + 0.5) / CGFloat(count)
            return CGPoint(x: x, y: y)
        }
    }
}
