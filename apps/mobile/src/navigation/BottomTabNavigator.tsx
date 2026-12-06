import React from 'react';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { BottomTabParamList } from './types';
import { useTheme } from '../theme';
import { useLanguage } from '../hooks/useLanguage';
import { TabBar } from '../components/TabBar';
import { Icon, type IconName } from '../components/ui/Icon';
import { useReducedMotion } from '../motion';
import { tabTransition } from '../shell/logic';
import { motion } from '../generated/tokens';
import {
  HomeScreen,
  BillNyayScreen,
  DaaviSetuScreen,
  BimaNyayScreen,
  SchemeSetuScreen,
  DawaCheckScreen,
} from '../screens';

const Tab = createBottomTabNavigator<BottomTabParamList>();

// The web's line icons (small tintable images), drawn in the tab's own colour.
const icon = (name: IconName) => ({ color }: { color: string }) => <Icon name={name} size={22} color={color} />;

export const BottomTabNavigator: React.FC = () => {
  const { colors } = useTheme();
  const { t } = useLanguage();
  const reduced = useReducedMotion();

  return (
    <Tab.Navigator
      tabBar={(props) => <TabBar {...props} />}
      screenOptions={{
        headerShown: false,
        sceneStyle: { backgroundColor: colors.bgBase },
        animation: tabTransition(reduced),
        transitionSpec: { animation: 'timing', config: { duration: motion.duration.base } },
      }}
    >
      <Tab.Screen name="Home" component={HomeScreen} options={{ tabBarLabel: t.tabs.home, tabBarIcon: icon({ action: 'home' }) }} />
      <Tab.Screen
        name="BillNyay"
        component={BillNyayScreen}
        options={{ tabBarLabel: t.tabs.billnyay, tabBarIcon: icon({ module: 'billnyay' }) }}
      />
      <Tab.Screen
        name="DaaviSetu"
        component={DaaviSetuScreen}
        options={{ tabBarLabel: t.tabs.daavisetu, tabBarIcon: icon({ module: 'daavisetu' }) }}
      />
      <Tab.Screen
        name="BimaNyay"
        component={BimaNyayScreen}
        options={{ tabBarLabel: t.tabs.bimanyay, tabBarIcon: icon({ module: 'bimanyay' }) }}
      />
      <Tab.Screen
        name="SchemeSetu"
        component={SchemeSetuScreen}
        options={{ tabBarLabel: t.tabs.schemesetu, tabBarIcon: icon({ module: 'schemesetu' }) }}
      />
      <Tab.Screen
        name="DawaCheck"
        component={DawaCheckScreen}
        options={{ tabBarLabel: t.tabs.dawacheck, tabBarIcon: icon({ module: 'dawacheck' }) }}
      />
    </Tab.Navigator>
  );
};
