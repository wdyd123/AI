from pathlib import Path
import re

ROOT = Path(r'C:\Users\12280\Documents\PlatformIO\Projects\stellaris_mod')
M = ROOT / '00001'
V = ROOT / 'reference/stellaris'
def read(p): return p.read_text(encoding='utf-8-sig')
def write(rel, text):
    p = M / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.strip()+'\n', encoding='utf-8-sig' if p.suffix == '.yml' else 'utf-8')
def block(text, key):
    m = re.search(r'(?m)^'+re.escape(key)+r'\s*=\s*\{', text)
    if not m: raise ValueError(key)
    start = text.index('{', m.start()); depth = 0
    # Game definitions used here contain no quoted braces.
    for i in range(start,len(text)):
        if text[i]=='{': depth+=1
        elif text[i]=='}':
            depth-=1
            if depth==0: return text[m.start():i+1]
    raise ValueError('unclosed '+key)

# Keep all legacy artwork for old saves; the new ship has ONE twelve-piece assembly.
asset = read(M/'gfx/models/planets/ori_halo.asset')
halves=[]
for number in ('01','02'):
    start=asset.index('name = "haloworld_full_complete_entity_'+number+'"')
    end=asset.index('\n}',start)
    half=asset[start:end]
    halves += re.findall(r'    locator = \{[^\n]+\}',half)
    halves += re.findall(r'    attach = \{[^\n]+\}',half)
assert len(halves)==24
write('gfx/models/ships/ori_halo_arkship.asset', '''
# Full Halo: original eight habitable + four technical ringworld segments.
# Only the inner wrapper tilts; the root inherits heading from the moving ship.
entity = {
    name = "ori_halo_arkship_entity"
    cull_radius = 200
    locator = { name = "part1" position = { 0 0 0 } }
    default_state = "idle"
    state = { name = "idle" }
    state = { name = "moving" }
    state = { name = "combat" }
    state = { name = "death" }
}
entity = {
    name = "ori_halo_arkship_section_entity"
    cull_radius = 200
    # Old effective scale: planet 0.7 * wrapper 0.9. New diameter is half.
    scale = 0.315
    locator = { name = "ring" position = { 0 0 0 } rotation = { 0 60 0 } }
    attach = { ring = "ori_halo_complete_ring_entity" }
    default_state = "idle"
    state = { name = "idle" }
}
entity = {
    name = "ori_halo_complete_ring_entity"
    cull_radius = 600
    default_state = "idle"
    state = { name = "idle" }
'''+'\n'.join(halves)+'\n}\n')

ship=block(read(V/'common/ship_sizes/29_nomads_dlc_ships.txt'),'civilian_arkship_tier_3')
ship=ship.replace('civilian_arkship_tier_3 =','ori_halo_arkship =',1)
ship=re.sub(r'\n\s*base_ship_size =[^\n]*','',ship)
ship=ship.replace('carries_colony = pc_ark','carries_colony = pc_ori_halo_ark')
ship=ship.replace('entity = civilian_arkship_01_stage_3_entity','entity = ori_halo_arkship_entity')
ship=ship.replace(block(ship,'\tsection_slots') if False else block(ship,'\tsection_slots'), '\tsection_slots = { "mid" = { locator = "part1" } }')
ship=ship.replace('collision_radius = @arkship_collision_radius_4','collision_radius = 145')
ship=re.sub(r'\n\s*(starbase_module_capacity_add|starbase_building_capacity_add|planet_max_districts_add) =[^\n]*','',ship)
ship=ship.replace('prerequisites = { "tech_arkship_tier_3" }','prerequisites = { "tech_halo_world" }')
ship=ship.replace(block(ship,'\tresources'), '''\tresources = {
        category = starbase_arkships
        upkeep = { energy = 50 alloys = 50 originium = 10 }
    }''')
ship=ship.replace(block(ship,'\tship_modifier'),'\tship_modifier = { }')
write('common/ship_sizes/ori_halo_arkship.txt', '# Based on 4.6.2 civilian tier-3 Arkship. Built by an engineering project.\n'+ship)
write('common/section_templates/ori_halo_arkship.txt','''
ship_section_template = {
    key = "ORI_HALO_ARKSHIP_CORE"
    ship_size = ori_halo_arkship
    fits_on_slot = mid
    entity = ori_halo_arkship_section_entity
    icon = "GFX_ship_part_core_mid"
    should_draw_components = no
}
''')
write('common/starbase_levels/ori_halo_arkship.txt','''
starbase_level_ori_halo = {
    ship_size = ori_halo_arkship
    starbase_capacity_used = 0
    picture = "GFX_arkship_blueprint_civilian_tier_3"
    show_in_outliner = yes
    display_shipyard_button = no
    potential_home_base = yes
    downgrade_potential = { always = no }
    ai_weight = { weight = 0 }
    module_slots = { }
    building_slots = { }
}
''')
write('common/planet_classes/ori_halo_arkship.txt','''
pc_ori_halo_ark = {
    # Ship-carried colonies render the ship instead of this fallback entity.
    entity = "continental_planet"
    icon = GFX_planet_type_ringworld
    picture = pc_ringworld
    climate = "artificial"
    initial = yes
    ringworld = yes
    starting_planet = no
    starting_district = district_rw_city
    planet_size = { min = 20 max = 20 }
    spawn_odds = 0
    colonizable = yes
    ideal = yes
    district_set = ring_world
    is_artificial_planet = yes
    has_colonization_influence_cost = no
    uses_alternative_skies_for_moons = no
    uses_alternative_skies_if_has_orbital_ring = no
    default_planet_selection = yes
    auto_trait_prio = { trait_auto_pc_ringworld_habitable_preference }
    modifier = { pop_environment_tolerance = 1.0 planet_resettlement_unemployed_destination_mult = 0.5 }
    carry_cap_per_free_district = @carry_cap_high
    single_build_queue = yes
}
''')

# Minimal vanilla overrides: only add the new hull to the two identity predicates.
triggers=read(V/'common/scripted_triggers/09_scripted_triggers_nomads.txt')
overrides=[]
for key,expr in [('is_arkship_ship','is_ship_size = ori_halo_arkship'),('is_arkship_starbase','has_starbase_size = ori_halo_arkship')]:
    b=block(triggers,key).replace('OR = {','OR = {\n        '+expr,1)
    overrides.append(b)
write('common/scripted_triggers/zz_ori_halo_arkship_compat.txt', '# 4.6.2 compatibility: retain every vanilla type; add Halo only.\n'+'\n\n'.join(overrides))

# Stage costs and times preserve the former full ring (both habitable sections).
oldmega=read(M/'common/megastructures/ori_halo_world.txt')
stages=[]
for key,newkey,cost,time,previous in [('halo_world_1','halo_world_1',2500,720,None),('halo_world_2_intermediate','halo_world_2_intermediate',6000,4800,'halo_world_1'),('halo_world_3_intermediate','halo_world_3_intermediate',10000,1500,'halo_world_2_intermediate')]:
    entity='construction_platform_entity' if previous is None else 'haloworld_seam_entity_01_full_entity_60'
    b=f'''{newkey} = {{
    entity = "{entity}"
    construction_entity = "{entity}"
    construction_scale = 0.5
    portrait = "GFX_megastructure_construction_background"
    place_entity_on_planet_plane = no
    use_planet_resource = no
    build_time = {time}
    show_in_outliner = yes
    prerequisites = {{ "tech_halo_world" }}
    resources = {{
        category = megastructures
        cost = {{ trigger = {{ country_uses_bio_ships = no }} alloys = {cost} }}
        cost = {{ trigger = {{ country_uses_bio_ships = yes }} alloys = {cost} mult = 0.5 }}
        cost = {{ trigger = {{ country_uses_bio_ships = yes }} food = {cost} mult = @halved_alloy_to_food_cost_ratio }}
        {'cost = { unity = 2500 }' if previous is None else ''}
    }}
'''
    if previous is None:
        b+='''    build_type = inside_gravity_well
    potential = { has_nomads_dlc = yes }
    possible = {
        is_inside_border = from
        custom_tooltip = {
            fail_text = ori_halo_capacity_required
            from = { ori_halo_has_capacity = yes }
        }
        NOT = { any_system_planet = { is_surveyed = { who = prev.from status = no } } }
    }
    placement_rules = { planet_possible = { always = no } }
    on_build_start = { from = { change_variable = { which = ori_halo_projects value = 1 } } }
    on_build_cancel = { from = { change_variable = { which = ori_halo_projects value = -1 } } }
'''
    else: b+=f'    upgrade_from = {{ {previous} }}\n    potential = {{ has_nomads_dlc = yes }}\n'
    if newkey=='halo_world_3_intermediate':
        b+='''    on_build_complete = {
        from = {
            set_country_flag = has_built_or_repaired_megastructure
            set_country_flag = has_ring_world
        }
        create_fleet = {
            effect = {
                set_owner = from
                create_ship = {
                    name = "NAME_Halo_Arkship"
                    random_existing_design = ori_halo_arkship
                    graphical_culture = civilian_arkship
                    effect = { ship_event = { id = ori_halo_ark.1 days = 1 } }
                }
                set_location = fromfrom
            }
        }
        from = { change_variable = { which = ori_halo_projects value = -1 } }
        remove_megastructure = fromfrom
    }
'''
    b+='    ai_weight = { factor = 10 }\n}\n'
    stages.append(b)
write('common/megastructures/ori_halo_world.txt','\n'.join(stages))
write('common/script_values/ori_halo_arkship.txt','''
ori_halo_used_capacity = {
    base = 0
    add = ori_halo_projects
    complex_trigger_modifier = {
        trigger = count_owned_ship
        parameters = { limit = { is_ship_size = ori_halo_arkship } }
        mode = add
    }
}
''')
write('common/scripted_triggers/ori_halo_arkship.txt','''
ori_halo_has_capacity = {
    # Recount owned ships so conquest and destruction cannot leave stale totals.
    check_variable = { which = ori_halo_capacity_used value < value:halo_world_limit }
}
ori_halo_can_fire = {
    is_ship_size = ori_halo_arkship
    is_disabled = no
    is_in_combat = no
    exists = solar_system
    fleet = { is_controlled_by = owner }
    NOT = { has_ship_flag = ori_halo_cooling }
    owner = { has_technology = tech_stellar_guidance }
}
''')
write('common/static_modifiers/ori_halo_arkship.txt','''
ori_halo_ark_colony = {
    country_modifier = { founder_species_growth_mult = 0.1 empire_size_pops_mult = -0.04 }
}
''')
write('common/decisions/ori_halo_arkship.txt','''
decision_ori_halo_fire = {
    owned_planets_only = yes
    icon = decision_planet_cracker
    potential = { is_planet_class = pc_ori_halo_ark exists = ship }
    allow = {
        custom_tooltip = { fail_text = ori_halo_ready_required ship = { ori_halo_can_fire = yes } }
        owner = { NOT = { has_country_flag = ori_halo_targeting } }
    }
    effect = {
        ship = { save_event_target_as = targeting_halo }
        owner = {
            set_timed_country_flag = { flag = ori_halo_targeting days = 360 }
            country_event = { id = halo.500 }
        }
    }
    ai_weight = { weight = 0 }
}
''')
write('events/ori_halo_arkship_events.txt','''
namespace = ori_halo_ark

ship_event = {
    id = ori_halo_ark.1
    hide_window = yes
    is_triggered_only = yes
    trigger = { is_ship_size = ori_halo_arkship }
    immediate = {
        colony = {
            set_planet_size = 20
            set_carrier_flag = colony_event
            add_modifier = { modifier = ori_halo_ark_colony days = -1 }
            owner = { country_event = { id = halo.1001 days = 1 } }
        }
    }
}

# Country monthly reconciliation also covers cancelled/lost construction sites.
country_event = {
    id = ori_halo_ark.2
    hide_window = yes
    is_triggered_only = yes
    immediate = {
        set_variable = { which = ori_halo_capacity_used value = 0 }
        every_owned_ship = {
            limit = { is_ship_size = ori_halo_arkship }
            owner = { change_variable = { which = ori_halo_capacity_used value = 1 } }
        }
        every_owned_megastructure = {
            limit = { OR = {
                is_megastructure_type = halo_world_1
                is_megastructure_type = halo_world_2_intermediate
                is_megastructure_type = halo_world_3_intermediate
            } }
            owner = { change_variable = { which = ori_halo_capacity_used value = 1 } }
        }
        country_event = { id = halo.1001 }
    }
}

# Unlike vanilla arkship.1027 this works for settled empires as well.
ship_event = {
    id = ori_halo_ark.3
    hide_window = yes
    is_triggered_only = yes
    trigger = { is_ship_size = ori_halo_arkship is_disabled = yes exists = owner }
    immediate = {
        owner = { save_event_target_as = ori_halo_recovery_owner remove_country_flag = ori_halo_targeting }
        fleet = {
            if = {
                limit = { NOT = { has_fleet_flag = ori_halo_recovery_active } }
                set_fleet_flag = ori_halo_recovery_active
                enable_special_project = {
                    name = ORI_RECOVER_HALO
                    location = this
                    owner = event_target:ori_halo_recovery_owner
                }
            }
        }
    }
}
ship_event = {
    id = ori_halo_ark.4
    hide_window = yes
    is_triggered_only = yes
    trigger = { is_ship_size = ori_halo_arkship }
    immediate = { owner = { country_event = { id = halo.503 } } }
}
''')
# Recovery project follows vanilla scope conventions, with no nomadic restriction.
project=read(V/'common/special_projects/06_projects_nomads.txt')
start=project.index('special_project = {',project.index('# location = the disabled fleet'))
project=block(project[start:],'special_project')
project=project.replace('RECOVER_DISABLED_NOMAD_VESSEL','ORI_RECOVER_HALO').replace('nomad_recovery_project_active','ori_halo_recovery_active')
write('common/special_projects/ori_halo_recovery.txt',project)
write('common/on_actions/ori_halo_arkship.txt','''
on_monthly_pulse_country = { events = { ori_halo_ark.2 } }
on_ship_disabled = { events = { ori_halo_ark.3 } }
''')

# Localisation for new interfaces; existing weapon localisation remains intact.
strings={
'NAME_Halo_Arkship':('光环方舟','Halo Arkship'),
'ori_halo_arkship':('光环方舟','Halo Arkship'),
'ori_halo_arkship_plural':('光环方舟','Halo Arkships'),
'ORI_HALO_ARKSHIP_CORE':('完整光环','Complete Halo'),
'starbase_level_ori_halo':('光环方舟','Halo Arkship'),
'pc_ori_halo_ark':('光环殖民地','Halo Colony'),
'pc_ori_halo_ark_desc':('承载于完整光环舰体上的移动环世界殖民地。','A mobile ringworld colony carried by a complete Halo vessel.'),
'decision_ori_halo_fire':('光环武器：选择目标','Halo Weapon: Select Targets'),
'decision_ori_halo_fire_desc':('打开光环武器控制台。冷却状态随舰船移动。','Open the Halo targeting console. Cooldown travels with this vessel.'),
'ori_halo_ready_required':('需要可控、未失能、脱离战斗且完成冷却的光环，以及恒星引导科技。','Requires a controlled, operational Halo outside combat, off cooldown, and Stellar Guidance technology.'),
'ori_halo_capacity_required':('已达到当前光环数量上限（包含在建光环）。','Halo capacity reached, including construction projects.'),
'ori_halo_ark_colony':('光环支持系统','Halo Support Systems'),
'ORI_RECOVER_HALO':('恢复失能光环','Recover Disabled Halo'),
'ORI_RECOVER_HALO_ARKSHIP_DESC':('派遣工程船恢复光环方舟的控制与动力。人口和建筑保留。','Dispatch a construction ship to restore control and propulsion. Population and buildings are preserved.'),
'ORI_RECOVER_HALO_WAYSTATION_DESC':('恢复光环。','Recover the Halo.'),
}
for language,idx in [('simp_chinese',0),('english',1)]:
    write(f'localisation/{language}/ori_halo_arkship_l_{language}.yml',f'l_{language}:\n'+'\n'.join(f' {key}:0 "{val[idx]}"' for key,val in strings.items()))
print('Halo hull, model, construction, recovery and localisation written.')
