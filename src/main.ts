import { levels } from './game/levels'
import { startApp } from './ui/app'
import './ui/style.css'

startApp(document.getElementById('app')!, levels)
