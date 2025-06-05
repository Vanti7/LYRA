import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtCharts
import "." as Components

Item {
    id: root
    width: parent.width
    height: parent.height

    required property var chartData
    
    // Propriété pour la période sélectionnée
    property int selectedPeriod: 0 // 0: 1 mois, 1: 3 mois, 2: 6 mois, 3: 1 an, 4: Tout
    
    // État de chargement simplifié
    property bool isLoading: !hasValidData()
    
    // Fonction utilitaire pour créer une date QML valide
    function createDate(year, month, day) {
        return new Date(Date.UTC(year, month, day))
    }

    // Fonction pour vérifier si les données sont valides
    function hasValidData() {
        if (!chartData) {
            console.log("BudgetCharts: Pas de chartData")
            return false
        }
        
        try {
            const monthlyData = chartData.monthlyData
            const expensesData = chartData.expensesByCategory
            
            console.log("BudgetCharts: Vérification des données:")
            console.log(" - monthlyData:", monthlyData ? monthlyData.length : "null")
            console.log(" - expensesByCategory:", expensesData ? expensesData.length : "null")
            
            return monthlyData && 
                   expensesData && 
                   monthlyData.length > 0 && 
                   expensesData.length > 0
        } catch (e) {
            console.error("BudgetCharts: Erreur lors de la vérification des données:", e)
            return false
        }
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 16
        visible: hasValidData()

        // En-tête avec titre et sélecteur de période
        RowLayout {
            Layout.fillWidth: true
            Layout.margins: 8
            spacing: 16

            Label {
                text: qsTr("Analyse du budget")
                font.pixelSize: 20
                font.bold: true
                Layout.alignment: Qt.AlignLeft
                color: "#FFFFFF"
            }

            Item { Layout.fillWidth: true }

            Button {
                id: refreshButton
                text: "⟳"
                font.pixelSize: 18
                Layout.preferredWidth: 40
                Layout.preferredHeight: 40
                
                contentItem: Text {
                    text: parent.text
                    color: parent.enabled ? "#FFFFFF" : "#808080"
                    font.pixelSize: parent.font.pixelSize
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }
                
                background: Rectangle {
                    color: parent.pressed ? "#388E3C" : (parent.hovered ? "#4CAF50" : "#2C2C2C")
                    radius: 4

                    // Animation de rotation
                    RotationAnimation on rotation {
                        id: refreshAnimation
                        from: 0
                        to: 360
                        duration: 1000
                        running: false
                    }
                }
                
                onClicked: {
                    // Démarrer l'animation
                    refreshAnimation.restart()
                    
                    // Forcer le rafraîchissement des données
                    if (chartData) {
                        if (typeof chartData.refresh === "function") {
                            chartData.refresh()
                        }
                        if (typeof chartData.forceUpdate === "function") {
                            chartData.forceUpdate()
                        }
                    }
                    
                    // Mettre à jour les graphiques après un court délai
                    refreshTimer.restart()
                }
            }

            // Timer pour le rafraîchissement différé
            Timer {
                id: refreshTimer
                interval: 100
                repeat: false
                onTriggered: {
                    if (chartData) {
                        if (chartData.monthlyData) {
                            chartData.monthlyDataChanged()
                        }
                        if (chartData.expensesByCategory) {
                            chartData.expensesByCategoryChanged()
                        }
                        updateCharts()
                    }
                }
            }

            ComboBox {
                id: periodSelector
                enabled: hasValidData()
                model: [
                    qsTr("Dernier mois"),
                    qsTr("3 derniers mois"),
                    qsTr("6 derniers mois"),
                    qsTr("Cette année"),
                    qsTr("Tout l'historique")
                ]
                currentIndex: root.selectedPeriod
                onCurrentIndexChanged: {
                    if (hasValidData()) {
                        root.selectedPeriod = currentIndex
                        updateCharts()
                    }
                }
            }
        }

        // Indicateur de chargement
        BusyIndicator {
            Layout.alignment: Qt.AlignCenter
            running: root.isLoading
            visible: root.isLoading
        }

        // Message d'absence de données
        Label {
            Layout.alignment: Qt.AlignCenter
            visible: !root.isLoading && !hasValidData()
            text: qsTr("Aucune donnée disponible")
            font.italic: true
            color: "#666"
        }

        // Conteneur des graphiques
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.minimumHeight: 400
            spacing: 16
            visible: hasValidData()

            // Conteneur des graphiques avec mise en page responsive
            GridLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.minimumHeight: 300
                columns: width >= 800 ? 2 : 1
                rowSpacing: 16
                columnSpacing: 16
                visible: hasValidData()

                // Camembert des dépenses
                Components.ExpensesPieChart {
                    id: expensePieChart
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    Layout.minimumHeight: 200
                    Layout.minimumWidth: 250
                    chartData: root.chartData
                }

                // Graphique d'évolution du solde
                Components.BalanceChart {
                    id: balanceChart
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    Layout.minimumHeight: 200
                    Layout.minimumWidth: 250
                    chartData: root.chartData
                }
            }
        }
    }

    // Fonction pour filtrer les données selon la période sélectionnée
    function filterDataByPeriod(data) {
        if (!data || !Array.isArray(data) || data.length === 0) return []
        
        const now = new Date()
        const cutoffDate = new Date()
        
        switch (root.selectedPeriod) {
            case 0: // Dernier mois
                cutoffDate.setMonth(now.getMonth() - 1)
                break
            case 1: // 3 derniers mois
                cutoffDate.setMonth(now.getMonth() - 3)
                break
            case 2: // 6 derniers mois
                cutoffDate.setMonth(now.getMonth() - 6)
                break
            case 3: // Cette année
                cutoffDate.setFullYear(now.getFullYear(), 0, 1)
                break
            case 4: // Tout l'historique
                return data
        }
        
        return data.filter(function(item) {
            try {
                const itemDate = new Date(item.month)
                return !isNaN(itemDate) && itemDate >= cutoffDate
            } catch (e) {
                console.error("Erreur lors du filtrage des données:", e)
                return false
            }
        })
    }

    function updatePieChart() {
        console.log("Updating pie chart with data:", JSON.stringify(chartData.expensesByCategory))
        expensePieSeries.clear()
        
        var totalExpenses = 0
        chartData.expensesByCategory.forEach(function(category) {
            totalExpenses += category.amount
        })
        
        if (totalExpenses > 0) {
            chartData.expensesByCategory.forEach(function(category) {
                if (category.amount > 0) {
                    var percentage = (category.amount / totalExpenses * 100).toFixed(1)
                    expensePieSeries.append(
                        category.category + "\n" + category.amount.toFixed(2) + "€\n" + percentage + "%",
                        category.amount
                    )
                }
            })
        } else {
            expensePieSeries.append("Aucune dépense", 1)
        }
    }

    function updateBarChart() {
        console.log("Updating bar chart with data:", JSON.stringify(chartData.monthlyData))
        var months = []
        var incomes = []
        var expenses = []
        
        chartData.monthlyData.forEach(function(data) {
            var date = new Date(data.month)
            months.push(date.toLocaleDateString(Qt.locale("fr_FR"), "MMM yyyy"))
            incomes.push(data.income)
            expenses.push(data.expenses)
        })
        
        axisX.categories = months
        incomeSet.values = incomes
        expenseSet.values = expenses
        
        var maxValue = Math.max(...incomes, ...expenses)
        axisY.max = maxValue * 1.2
    }

    function updateBalanceChart() {
        console.log("Updating balance chart with data:", JSON.stringify(chartData.monthlyData))
        balanceSeries.clear()
        
        var minBalance = 0
        var maxBalance = 0
        var minDate = null
        var maxDate = null
        var lastBalance = 0
        
        // Traiter les données historiques
        chartData.monthlyData.forEach(function(data) {
            var date = new Date(data.month)
            var timestamp = date.getTime()
            var balance = data.balance
            lastBalance = balance
            
            if (minDate === null || date < minDate) minDate = date
            if (maxDate === null || date > maxDate) maxDate = date
            minBalance = Math.min(minBalance, balance)
            maxBalance = Math.max(maxBalance, balance)
            
            balanceSeries.append(timestamp, balance)
        })
        
        // Ajouter le point pour la date du jour
        var today = new Date()
        today.setHours(0, 0, 0, 0)
        
        // Si maxDate existe et est différent du mois en cours, ajouter le point d'aujourd'hui
        if (maxDate && (maxDate.getMonth() !== today.getMonth() || maxDate.getFullYear() !== today.getFullYear())) {
            balanceSeries.append(today.getTime(), lastBalance)
            maxDate = today
            
            // Mettre à jour les valeurs min/max si nécessaire
            minBalance = Math.min(minBalance, lastBalance)
            maxBalance = Math.max(maxBalance, lastBalance)
        }
        
        if (minDate && maxDate) {
            // Ajouter une marge de 10% pour les dates
            var timeRange = maxDate.getTime() - minDate.getTime()
            var margin = timeRange * 0.1
            
            // S'assurer que la marge minimale est d'au moins 15 jours
            var minMargin = 15 * 24 * 60 * 60 * 1000
            margin = Math.max(margin, minMargin)
            
            balanceAxisX.min = new Date(minDate.getTime() - margin)
            balanceAxisX.max = new Date(maxDate.getTime() + margin)
            
            // Ajouter une marge de 20% pour les valeurs avec un minimum de 100€
            var valueRange = maxBalance - minBalance
            var valueMargin = Math.max(valueRange * 0.2, 100)
            
            balanceAxisY.min = minBalance - valueMargin
            balanceAxisY.max = maxBalance + valueMargin
        }
    }

    function updateCharts() {
        if (!hasValidData()) {
            console.log("BudgetCharts: Pas de données valides pour la mise à jour")
            return
        }

        try {
            console.log("BudgetCharts: Mise à jour des graphiques")
            if (expensePieChart) {
                expensePieChart.update()
            }
            if (balanceChart) {
                balanceChart.update()
            }
        } catch (e) {
            console.error("BudgetCharts: Erreur lors de la mise à jour des graphiques:", e)
        }
    }

    // Connexion aux changements de données
    Connections {
        target: chartData
        enabled: chartData !== null

        function onMonthlyDataChanged() {
            console.log("BudgetCharts: monthlyData changé")
            Qt.callLater(updateCharts)
        }

        function onExpensesByCategoryChanged() {
            console.log("BudgetCharts: expensesByCategory changé")
            Qt.callLater(updateCharts)
        }
    }

    Component.onCompleted: {
        console.log("BudgetCharts: Initialisation...")
        if (chartData) {
            console.log("BudgetCharts: Données initiales disponibles")
            if (chartData.monthlyData) {
                console.log("BudgetCharts: monthlyData:", JSON.stringify(chartData.monthlyData))
            }
            if (chartData.expensesByCategory) {
                console.log("BudgetCharts: expensesByCategory:", JSON.stringify(chartData.expensesByCategory))
            }
            Qt.callLater(updateCharts)
        }
    }
}
