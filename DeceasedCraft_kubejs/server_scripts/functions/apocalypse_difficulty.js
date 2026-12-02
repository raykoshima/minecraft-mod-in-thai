priority: 2
function getRandomArmorSetFromBiome(biomeTags) {
    const biomeMap = {
        "deceasedcraft:highrise_office": [
            'armorset:construction',
            'armorset:police',
            'armorset:royal_canada_police_officer'
        ],
        "deceasedcraft:highrise_residential": [
            'armorset:fire_figther',
            'armorset:football',
            'armorset:general'
        ],
        "deceasedcraft:highrise_hotel": [
            'armorset:un_armor',
            'armorset:hazmat_suit',
            'armorset:military_riot_armor',
            'armorset:military_urban'
        ],
        "deceasedcraft:retail_district": [
            'armorset:un_armor',
            'armorset:hazmat_suit',
            'armorset:military_riot_armor',
            'armorset:military_urban'
        ],
        "deceasedcraft:wasteland": [
            'armorset:swatriotcontrol',
            'armorset:bombsquad',
            'armorset:juggernaut',
            'armorset:swat',
            'armorset:soldier',
            'armorset:spec_ops',
            'armorset:biohazard_enemy'
        ]
    };

    for (let tag in biomeMap) {
        if (biomeTags.contains(tag)) {
            let sets = biomeMap[tag];
            let randomSet = sets[Math.floor(Math.random() * sets.length)];
            return Ingredient.of('#' + randomSet).getStacks();
        }
    }

    return [];
}

function getRandomWeaponFromBiome(biomeTags) {
    if (biomeTags.contains("deceasedcraft:highrise_office") ||
        biomeTags.contains("deceasedcraft:highrise_residential"))
    {
        let weaponList = Ingredient.of('#forge:repair/iron').getStacks();
        let randomWeapon = weaponList.toArray()[Math.floor(Math.random() * weaponList.size() - 1)];
        return randomWeapon.id.toString();
    }
    if (biomeTags.contains("deceasedcraft:highrise_hotel") ||
        biomeTags.contains("deceasedcraft:retail_district"))
    {
        let weaponList = Ingredient.of('#forge:repair/steel').getStacks();
        let randomWeapon = weaponList.toArray()[Math.floor(Math.random() * weaponList.size() - 1)];
        return randomWeapon.id.toString();
    }
    if (biomeTags.contains("deceasedcraft:wasteland"))
    {
        let weaponList = Ingredient.of('#forge:repair/netherite_scrap').getStacks();
        let randomWeapon = weaponList.toArray()[Math.floor(Math.random() * weaponList.size() - 1)];
        return randomWeapon.id.toString();
    }
    return "";
}

// Apocalypse Mode Zombie Modifiers
EntityEvents.spawned(event => {
    const { entity, server } = event
    if (entity.type != 'minecraft:zombie') return;
    if (!server.persistentData.getBoolean('apocalypseMode'))
    {
        entity.mergeNbt(`{ForgeData:{"enhancedai:miner": 0b}}`)
        return
    }
    // If it's in apocalypse mode, we first make all the zombies normal, the rest 5% will be mining zombie.
    if (Math.random() > 0.1)
    {
        entity.mergeNbt(`{ForgeData:{"enhancedai:miner": 0b}}`)
    }
    else
    {
        entity.mergeNbt(`{ForgeData:{"enhancedai:time_to_break_multiplier": 2.0}}`)
    }

    // Adding ender pearl with 5% chance
    if (Math.random() < 0.05)
    {
        let biomeTags = entity.level.getBiome(entity.blockPosition()).getTagKeys().map(key => key.location().toString()).toList();
        if (biomeTags.contains("deceasedcraft:highrise_office") || 
            biomeTags.contains("deceasedcraft:highrise_residential") || 
            biomeTags.contains("deceasedcraft:highrise_hotel") || 
            biomeTags.contains("deceasedcraft:retail_district") || 
            biomeTags.contains("deceasedcraft:wasteland"))
        {
            entity.mergeNbt(`{HandItems:[{id:"minecraft:ender_pearl",Count:1b},{}],HandDropChances:[0.0f,0.0f]}`)
        }
    }
    // Adding weapons with 10% chance
    if (Math.random() < 0.1)
    {
        let biomeTags = entity.level.getBiome(entity.blockPosition()).getTagKeys().map(key => key.location().toString()).toList();
        if (biomeTags.contains("deceasedcraft:highrise_office") || 
            biomeTags.contains("deceasedcraft:highrise_residential") || 
            biomeTags.contains("deceasedcraft:highrise_hotel") || 
            biomeTags.contains("deceasedcraft:retail_district") || 
            biomeTags.contains("deceasedcraft:wasteland"))
        {
            entity.mergeNbt(`{HandItems:[{id:"${getRandomWeaponFromBiome(biomeTags)}",Count:1b},{}],HandDropChances:[0.025f,0.025f]}`)
        }
    }

    // Adding armor with 10% chance
    if (Math.random() < 0.1)
    {
        let biomeTags = entity.level.getBiome(entity.blockPosition()).getTagKeys().map(key => key.location().toString()).toList();
        let armorItems = getRandomArmorSetFromBiome(biomeTags);
        if (!armorItems || armorItems.length === 0) return;
        if (!armorItems.isEmpty()) {
            let boots = "", leggings = "", chestplate = "", helmet = ""
            armorItems.forEach(item => {
                let id = item.id.toString()
                let count = item.count || 1
                if (id.includes('_helmet')) helmet = `{id:"${id}",Count:${count}b}`
                else if (id.includes('_chestplate')) chestplate = `{id:"${id}",Count:${count}b}`
                else if (id.includes('_leggings')) leggings = `{id:"${id}",Count:${count}b}`
                else if (id.includes('_boots')) boots = `{id:"${id}",Count:${count}b}`
            })
            
            let armorNbtString = `{ArmorItems:[${boots || '{}'},${leggings || '{}'},${chestplate || '{}'},${helmet || '{}'}]}`
            entity.mergeNbt(armorNbtString)
        }
    }
    
})

ServerEvents.commandRegistry(event => {
  const { commands: Commands } = event;

  event.register(
    Commands.literal('apocalypseMode')
      .requires(src => src.hasPermission(0))
      .then(
        Commands.literal('enable')
          .executes(ctx => {
            let server = ctx.source.server;
            if (!server.isDedicated() || ctx.source.hasPermission(2)) {
              server.persistentData.putBoolean('apocalypseMode', true);
              ctx.source.sendSuccess(Text.translate('deceasedcraft.apocalypse_mode.enabled').red(), true);
              return 1;
            } else {
              ctx.source.sendFailure(Text.translate('deceasedcraft.apocalypse_mode.no_permission').red());
              return 0;
            }
          })
      )
      .then(
        Commands.literal('disable')
          .executes(ctx => {
            let server = ctx.source.server;
            if (!server.isDedicated() || ctx.source.hasPermission(2)) {
              server.persistentData.putBoolean('apocalypseMode', false);
              ctx.source.sendSuccess(Text.translate('deceasedcraft.apocalypse_mode.disabled').green(), true);
              return 1;
            } else {
              ctx.source.sendFailure(Text.translate('deceasedcraft.apocalypse_mode.no_permission').red());
              return 0;
            }
          })
      )
      .then(
        Commands.literal('status')
          .executes(ctx => {
            let currentState = ctx.source.server.persistentData.getBoolean('apocalypseMode');
            ctx.source.sendSuccess(Text.translate('deceasedcraft.apocalypse_mode.status', Text.translate(currentState ? 'deceasedcraft.apocalypse_mode.on' : 'deceasedcraft.apocalypse_mode.off')).green(), false);
            return 1;
          })
      )
  );
})